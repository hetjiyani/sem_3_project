(function () {
    const meta = window.DEV_META || { dbName: "linkedin_jobs", categoryToTable: {}, tables: [] };
    let config = { LOCATION: "Ahmedabad", SCROLL_LIMIT: 300, AUTO_SYNC_DB: true, HEADLESS: false, JOB_CATEGORIES: {} };
    const selectedCats = new Set();
    let activeDbTable = meta.tables[0] || "ai_ml";
    let dbOffset = 0;
    const dbLimit = 30;
    let pollTimer = null;

    function toast(msg, kind) {
        const stack = document.getElementById("toastStack");
        const el = document.createElement("div");
        el.className = "toast" + (kind ? " " + kind : "");
        el.textContent = msg;
        stack.appendChild(el);
        setTimeout(() => el.remove(), 3200);
    }

    async function api(url, opts) {
        const res = await fetch(url, opts);
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Request failed.");
        return data;
    }

    // Theme (matches Admin dark cinema default + soft glare-free light mode)
    const themeBtn = document.getElementById("themeToggle");
    const THEME_KEY = "job360-dev-theme";
    function applyTheme(t) {
        const mode = t === "light" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", mode);
        document.documentElement.setAttribute("data-bs-theme", mode);
        if (themeBtn) {
            themeBtn.innerHTML =
                mode === "dark"
                    ? '<i class="bi bi-sun me-1"></i>Light Mode'
                    : '<i class="bi bi-moon-stars me-1"></i>Dark Mode';
        }
    }
    applyTheme(localStorage.getItem(THEME_KEY) || "dark");
    themeBtn.addEventListener("click", () => {
        const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
        localStorage.setItem(THEME_KEY, next);
        applyTheme(next);
    });

    // Mobile drawer
    const sidebar = document.getElementById("devSidebar");
    const overlay = document.getElementById("sidebarOverlay");
    document.getElementById("menuBtn").addEventListener("click", () => {
        sidebar.classList.add("open");
        overlay.classList.add("open");
    });
    overlay.addEventListener("click", () => {
        sidebar.classList.remove("open");
        overlay.classList.remove("open");
    });

    // Tabs
    const tabMeta = {
        config: ["Scraper Settings", "Manage location, scroll depth, and job search keywords"],
        runner: ["Live Runner", "Start or stop LinkedIn scraping and watch live logs"],
        sync: ["Import JSON", "Save files from developer_side/linkedin_json into " + meta.dbName],
        browser: ["Database", "View, filter, or delete jobs stored in " + meta.dbName],
    };

    function switchTab(tab) {
        document.querySelectorAll(".nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
        document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.dataset.panel === tab));
        document.getElementById("pageTitle").textContent = tabMeta[tab][0];
        document.getElementById("pageSubtitle").textContent = tabMeta[tab][1];
        sidebar.classList.remove("open");
        overlay.classList.remove("open");
        if (tab === "sync") loadJsonFiles();
        if (tab === "browser") loadDbStatsAndJobs();
        if (tab === "runner") pollStatus();
    }

    document.querySelectorAll(".nav-btn").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));

    // Health check
    async function checkHealth() {
        const dot = document.getElementById("dbHealthDot");
        const txt = document.getElementById("dbHealthText");
        try {
            const data = await api("/api/health");
            dot.className = "dot " + (data.db_connected ? "ok" : "err");
            txt.textContent = data.db_connected ? "MySQL connected" : "MySQL offline";
            const ideDb = document.getElementById("ideDbText");
            if (ideDb) ideDb.textContent = data.db_connected ? meta.dbName + " (online)" : meta.dbName + " (offline)";
        } catch (e) {
            dot.className = "dot err";
            txt.textContent = "Server error";
            const ideDb = document.getElementById("ideDbText");
            if (ideDb) ideDb.textContent = meta.dbName + " (error)";
        }
    }

    // ============ CONFIG (start.py) ============
    function fillSettings() {
        document.getElementById("cfgLocation").value = config.LOCATION || "Ahmedabad";
        document.getElementById("cfgScrollLimit").value = config.SCROLL_LIMIT || 300;
        document.getElementById("cfgAutoSync").checked = Boolean(config.AUTO_SYNC_DB);
        document.getElementById("cfgHeadless").checked = Boolean(config.HEADLESS);
    }

    function collectSettings() {
        config.LOCATION = document.getElementById("cfgLocation").value.trim() || "Ahmedabad";
        config.SCROLL_LIMIT = Number(document.getElementById("cfgScrollLimit").value) || 300;
        config.AUTO_SYNC_DB = document.getElementById("cfgAutoSync").checked;
        config.HEADLESS = document.getElementById("cfgHeadless").checked;
    }

    function renderCategories() {
        const grid = document.getElementById("categoriesGrid");
        grid.innerHTML = "";
        const entries = Object.entries(config.JOB_CATEGORIES || {});
        document.getElementById("catCount").textContent = String(entries.length);

        entries.forEach(([cat, keywords]) => {
            const card = document.createElement("div");
            card.className = "cat-card";

            const head = document.createElement("div");
            head.className = "cat-head";
            const label = document.createElement("label");
            label.className = "cat-title";
            const cb = document.createElement("input");
            cb.type = "checkbox";
            cb.checked = selectedCats.has(cat);
            cb.addEventListener("change", () => {
                if (cb.checked) selectedCats.add(cat);
                else selectedCats.delete(cat);
            });
            const titleSpan = document.createElement("span");
            titleSpan.textContent = cat;
            label.appendChild(cb);
            label.appendChild(titleSpan);

            const tableTag = document.createElement("span");
            tableTag.className = "cat-table-tag";
            tableTag.textContent = meta.categoryToTable[cat] || "table";

            head.appendChild(label);
            head.appendChild(tableTag);
            card.appendChild(head);

            const list = document.createElement("div");
            list.className = "kw-list";
            keywords.forEach((kw, idx) => {
                const chip = document.createElement("span");
                chip.className = "kw-chip";
                const text = document.createElement("span");
                text.textContent = kw;

                const runBtn = document.createElement("button");
                runBtn.type = "button";
                runBtn.className = "kw-run";
                runBtn.title = "Scrape only '" + kw + "'";
                runBtn.textContent = "\u25B6";
                runBtn.addEventListener("click", () => startSingleScrape(cat, kw));

                const delBtn = document.createElement("button");
                delBtn.type = "button";
                delBtn.title = "Remove keyword";
                delBtn.innerHTML = "&times;";
                delBtn.addEventListener("click", () => {
                    config.JOB_CATEGORIES[cat].splice(idx, 1);
                    renderCategories();
                });

                chip.appendChild(text);
                chip.appendChild(runBtn);
                chip.appendChild(delBtn);
                list.appendChild(chip);
            });
            card.appendChild(list);

            const addRow = document.createElement("div");
            addRow.className = "kw-add-row";
            const input = document.createElement("input");
            input.type = "text";
            input.className = "input";
            input.placeholder = "Add keyword...";
            const addBtn = document.createElement("button");
            addBtn.type = "button";
            addBtn.className = "btn btn-secondary btn-sm";
            addBtn.textContent = "+ Add";

            function addKw() {
                const val = input.value.trim();
                if (!val) return;
                if (config.JOB_CATEGORIES[cat].some((x) => x.toLowerCase() === val.toLowerCase())) {
                    toast("Keyword already exists in " + cat + ".", "warn");
                    return;
                }
                config.JOB_CATEGORIES[cat].push(val);
                input.value = "";
                renderCategories();
            }
            addBtn.addEventListener("click", addKw);
            input.addEventListener("keydown", (e) => {
                if (e.key === "Enter") { e.preventDefault(); addKw(); }
            });
            addRow.appendChild(input);
            addRow.appendChild(addBtn);
            card.appendChild(addRow);

            grid.appendChild(card);
        });
    }

    async function loadConfig() {
        const data = await api("/api/config");
        config = data.config;
        fillSettings();
        renderCategories();
    }

    async function saveConfig() {
        collectSettings();
        const data = await api("/api/config", {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(config),
        });
        config = data.config;
        fillSettings();
        renderCategories();
        toast("Saved to scraper_config.json (used by start.py).", "ok");
    }

    document.getElementById("saveConfigBtn").addEventListener("click", () => {
        saveConfig().catch((e) => toast(e.message, "warn"));
    });
    document.getElementById("resetConfigBtn").addEventListener("click", async () => {
        try {
            const data = await api("/api/config/reset", { method: "POST" });
            config = data.config;
            fillSettings();
            renderCategories();
            toast("Config reset to original start.py defaults.", "ok");
        } catch (e) { toast(e.message, "warn"); }
    });
    document.getElementById("selectAllCatsBtn").addEventListener("click", () => {
        Object.keys(config.JOB_CATEGORIES).forEach((c) => selectedCats.add(c));
        renderCategories();
    });
    document.getElementById("clearAllCatsBtn").addEventListener("click", () => {
        selectedCats.clear();
        renderCategories();
    });

    async function startScrape(payload) {
        try {
            await saveConfig();
            await api("/api/scraper/start", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });
            toast("Scraper started!", "ok");
            switchTab("runner");
            ensurePolling();
        } catch (e) { toast(e.message, "warn"); }
    }

    function startSingleScrape(cat, kw) {
        startScrape({ single_category: cat, single_keyword: kw });
    }

    document.getElementById("runSelectedBtn").addEventListener("click", () => {
        if (!selectedCats.size) {
            toast("Select at least one category checkbox first.", "warn");
            return;
        }
        startScrape({ selected_categories: Array.from(selectedCats) });
    });
    document.getElementById("runAllBtn").addEventListener("click", () => startScrape({}));
    document.getElementById("runnerStartAllBtn").addEventListener("click", () => startScrape({}));
    document.getElementById("runnerStopBtn").addEventListener("click", async () => {
        try {
            await api("/api/scraper/stop", { method: "POST" });
            toast("Stop signal sent.");
            pollStatus();
        } catch (e) { toast(e.message, "warn"); }
    });

    // ============ RUNNER STATUS ============
    async function pollStatus() {
        try {
            const s = await api("/api/scraper/status");
            const chip = document.getElementById("globalRunStatus");
            chip.textContent = s.running ? "Running" : "Idle";
            chip.classList.toggle("running", s.running);
            const termWin = document.getElementById("termWindow");
            if (termWin) termWin.classList.toggle("is-running", s.running);
            const termBadge = document.getElementById("termLiveBadge");
            if (termBadge) {
                termBadge.textContent = s.running ? "STREAMING" : "IDLE";
                termBadge.classList.toggle("streaming", s.running);
            }
            const ideRun = document.getElementById("ideRunState");
            if (ideRun) {
                ideRun.innerHTML = s.running
                    ? '<i class="bi bi-circle-fill ide-sb-dot live"></i> scraping...'
                    : '<i class="bi bi-circle-fill ide-sb-dot"></i> ready';
            }
            document.getElementById("runStateLabel").textContent = s.running ? "Running" : "Idle";
            document.getElementById("runProgressText").textContent = s.completed_tasks + " / " + s.total_tasks;
            document.getElementById("runCurrentCat").textContent = s.current_category || "\u2014";
            document.getElementById("runCurrentKw").textContent = s.current_keyword || "\u2014";
            const pct = s.total_tasks ? Math.round((s.completed_tasks / s.total_tasks) * 100) : 0;
            document.getElementById("runProgressBar").style.width = pct + "%";
            document.getElementById("runnerStopBtn").disabled = !s.running;
            document.getElementById("runnerStartAllBtn").disabled = s.running;

            const errBanner = document.getElementById("runErrorBanner");
            if (s.last_error) {
                errBanner.textContent = "Last error: " + s.last_error;
                errBanner.classList.remove("hidden");
            } else {
                errBanner.classList.add("hidden");
            }

            const consoleEl = document.getElementById("logConsole");
            if (s.logs && s.logs.length) {
                consoleEl.textContent = s.logs.join("\n");
                consoleEl.scrollTop = consoleEl.scrollHeight;
            }
            if (!s.running && pollTimer) {
                clearInterval(pollTimer);
                pollTimer = null;
            }
        } catch (e) {}
    }

    function ensurePolling() {
        pollStatus();
        if (!pollTimer) pollTimer = setInterval(pollStatus, 2000);
    }

    // ============ JSON -> MYSQL SYNC ============
    async function loadJsonFiles() {
        const tbody = document.getElementById("jsonFilesBody");
        try {
            const data = await api("/api/json-files");
            document.getElementById("jsonFolderPath").textContent = data.folder;
            tbody.innerHTML = "";
            if (!data.files.length) {
                tbody.innerHTML = '<tr><td colspan="5" style="text-align:center;color:var(--muted);">No JSON files in linkedin_json/ yet. Run the scraper or place your existing JSON files there.</td></tr>';
                return;
            }
            data.files.forEach((f) => {
                const tr = document.createElement("tr");
                const tdFile = document.createElement("td");
                tdFile.innerHTML = "<strong></strong>";
                tdFile.querySelector("strong").textContent = f.file_name;

                const tdTable = document.createElement("td");
                tdTable.textContent = f.table_name || "Unrecognized";

                const tdCount = document.createElement("td");
                tdCount.textContent = String(f.job_count);

                const tdSize = document.createElement("td");
                tdSize.textContent = f.size_kb + " KB";

                const tdAct = document.createElement("td");
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "btn btn-primary btn-sm";
                btn.textContent = "Import";
                btn.disabled = !f.table_name;
                btn.addEventListener("click", () => importJson(f.file_name));
                tdAct.appendChild(btn);

                tr.append(tdFile, tdTable, tdCount, tdSize, tdAct);
                tbody.appendChild(tr);
            });
        } catch (e) {
            tbody.innerHTML = '<tr><td colspan="5" style="color:var(--danger);">' + e.message + "</td></tr>";
        }
    }

    async function importJson(fileName) {
        const updateExisting = document.getElementById("syncUpdateExisting").checked;
        const box = document.getElementById("syncResultBox");
        try {
            const data = await api("/api/db/import-json", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ file_name: fileName || null, update_existing: updateExisting }),
            });
            const s = data.summary;
            box.classList.remove("hidden");
            if (data.mode === "single") {
                box.textContent = `Imported ${s.file} \u2192 ${s.table}: inserted=${s.inserted}, updated=${s.updated}, skipped=${s.skipped}`;
                toast("JSON synced to " + meta.dbName + "!", "ok");
            } else {
                const hasErrors = s.errors && s.errors.length > 0;
                const errDetail = hasErrors
                    ? " | errors: " + s.errors.map((err) => `${err.file}: ${err.error}`).join("; ")
                    : "";
                box.textContent = `Synced ${s.files_processed} file(s): inserted=${s.inserted}, updated=${s.updated}, skipped=${s.skipped}${errDetail}`;
                toast(
                    hasErrors
                        ? `Sync finished with ${s.errors.length} error(s). Check details below.`
                        : "JSON synced to " + meta.dbName + "!",
                    hasErrors ? "warn" : "ok"
                );
            }
            checkHealth();
        } catch (e) {
            toast(e.message, "warn");
        }
    }

    document.getElementById("refreshJsonBtn").addEventListener("click", loadJsonFiles);
    document.getElementById("importAllJsonBtn").addEventListener("click", () => importJson(null));

    // ============ DATABASE BROWSER ============
    async function loadDbStatsAndJobs() {
        try {
            const stats = await api("/api/db/stats");
            document.getElementById("statTotalJobs").textContent = String(stats.total_jobs);
            document.getElementById("statLocations").textContent = String(stats.locations);

            const pills = document.getElementById("dbTablePills");
            pills.innerHTML = "";
            meta.tables.forEach((t) => {
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = "table-pill" + (t === activeDbTable ? " active" : "");
                btn.innerHTML = t + "<span>(" + (stats.tables[t] ?? 0) + ")</span>";
                btn.addEventListener("click", () => {
                    activeDbTable = t;
                    dbOffset = 0;
                    loadDbStatsAndJobs();
                });
                pills.appendChild(btn);
            });
            await loadDbJobs();
        } catch (e) {
            document.getElementById("dbJobsBody").innerHTML =
                '<tr><td colspan="6" style="color:var(--danger);">' + e.message + "</td></tr>";
        }
    }

    async function loadDbJobs() {
        const search = document.getElementById("dbSearchInput").value.trim();
        const loc = document.getElementById("dbLocationInput").value.trim();
        const qs = new URLSearchParams({ table: activeDbTable, search, location: loc, limit: dbLimit, offset: dbOffset });
        const tbody = document.getElementById("dbJobsBody");
        try {
            const data = await api("/api/db/jobs?" + qs.toString());
            tbody.innerHTML = "";
            document.getElementById("dbResultMeta").textContent =
                `Table: ${data.table} | Showing ${data.items.length} of ${data.total} jobs`;
            document.getElementById("dbPrevBtn").disabled = dbOffset === 0;
            document.getElementById("dbNextBtn").disabled = dbOffset + dbLimit >= data.total;

            if (!data.items.length) {
                tbody.innerHTML = '<tr><td colspan="6" style="text-align:center;color:var(--muted);">No jobs found in this table.</td></tr>';
                return;
            }
            data.items.forEach((j) => {
                const tr = document.createElement("tr");
                const tdJob = document.createElement("td");
                const wrap = document.createElement("div");
                wrap.className = "job-cell";
                if (j.company_logo) {
                    const img = document.createElement("img");
                    img.className = "job-logo";
                    img.src = j.company_logo;
                    img.alt = "";
                    img.onerror = () => { img.style.display = "none"; };
                    wrap.appendChild(img);
                }
                const titleLink = document.createElement(j.job_url ? "a" : "span");
                if (j.job_url) { titleLink.href = j.job_url; titleLink.target = "_blank"; titleLink.rel = "noopener"; }
                titleLink.textContent = j.job_title || j.job_id;
                wrap.appendChild(titleLink);
                tdJob.appendChild(wrap);

                const tdComp = document.createElement("td");
                if (j.company_url) {
                    const a = document.createElement("a");
                    a.href = j.company_url; a.target = "_blank"; a.rel = "noopener";
                    a.textContent = j.company_name || "\u2014";
                    tdComp.appendChild(a);
                } else {
                    tdComp.textContent = j.company_name || "\u2014";
                }

                const tdLoc = document.createElement("td");
                tdLoc.textContent = j.location || "\u2014";

                const tdKw = document.createElement("td");
                tdKw.textContent = j.search_keyword || "\u2014";

                const tdDate = document.createElement("td");
                tdDate.textContent = j.posted_text || j.posted_date || "\u2014";

                const tdAct = document.createElement("td");
                const del = document.createElement("button");
                del.type = "button";
                del.className = "btn btn-danger btn-sm";
                del.textContent = "Delete";
                del.addEventListener("click", async () => {
                    try {
                        await api(`/api/db/jobs/${activeDbTable}/${encodeURIComponent(j.job_id)}`, { method: "DELETE" });
                        toast("Job deleted.", "ok");
                        loadDbStatsAndJobs();
                    } catch (e) { toast(e.message, "warn"); }
                });
                tdAct.appendChild(del);

                tr.append(tdJob, tdComp, tdLoc, tdKw, tdDate, tdAct);
                tbody.appendChild(tr);
            });
        } catch (e) {
            tbody.innerHTML = '<tr><td colspan="6" style="color:var(--danger);">' + e.message + "</td></tr>";
        }
    }

    document.getElementById("refreshDbBtn").addEventListener("click", loadDbStatsAndJobs);
    document.getElementById("dbSearchBtn").addEventListener("click", () => { dbOffset = 0; loadDbJobs(); });
    document.getElementById("dbPrevBtn").addEventListener("click", () => { dbOffset = Math.max(0, dbOffset - dbLimit); loadDbJobs(); });
    document.getElementById("dbNextBtn").addEventListener("click", () => { dbOffset += dbLimit; loadDbJobs(); });

    checkHealth();
    loadConfig().catch((e) => toast(e.message, "warn"));
    pollStatus();
})();
