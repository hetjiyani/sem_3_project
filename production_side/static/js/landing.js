/* =========================================
   JOB360 - LANDING PAGE INTERACTIONS
   ========================================= */

(function () {
    const MOON_SVG =
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>';
    const SUN_SVG =
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<circle cx="12" cy="12" r="5"></circle>' +
        '<line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line>' +
        '<line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>' +
        '<line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line>' +
        '<line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>';

    // Theme toggle synced with the main dashboard (localStorage "job360-cinema-theme")
    const THEME_KEY = "job360-cinema-theme";
    const themeIcon = document.getElementById("lpThemeIcon");
    const themeBtn = document.getElementById("lpThemeToggle");

    function applyTheme(theme) {
        const mode = theme === "light" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", mode);
        document.documentElement.setAttribute("data-bs-theme", mode);
        const isDark = mode === "dark";
        if (themeIcon) themeIcon.innerHTML = isDark ? SUN_SVG : MOON_SVG;
        if (themeBtn) themeBtn.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
    }

    let saved = "dark";
    try { saved = localStorage.getItem(THEME_KEY) || "dark"; } catch (e) {}
    applyTheme(saved);

    if (themeBtn) {
        themeBtn.addEventListener("click", function () {
            const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
            try { localStorage.setItem(THEME_KEY, next); } catch (e) {}
            applyTheme(next);
        });
    }

    // Mobile nav toggle
    const menuBtn = document.getElementById("lpMenuBtn");
    const links = document.getElementById("lpLinks");
    if (menuBtn && links) {
        menuBtn.addEventListener("click", function () {
            const open = links.classList.toggle("open");
            menuBtn.setAttribute("aria-expanded", String(open));
        });
        links.querySelectorAll("a").forEach(function (a) {
            a.addEventListener("click", function () {
                links.classList.remove("open");
                menuBtn.setAttribute("aria-expanded", "false");
            });
        });
    }

    // Interactive Hero Preview Tabs
    const tabs = document.querySelectorAll(".lp-ptab");
    const panes = document.querySelectorAll(".lp-pane");
    tabs.forEach(function (tab) {
        tab.addEventListener("click", function () {
            const target = tab.dataset.preview;
            tabs.forEach(function (t) {
                t.classList.toggle("active", t === tab);
                t.setAttribute("aria-selected", String(t === tab));
            });
            panes.forEach(function (p) {
                p.classList.toggle("active", p.dataset.pane === target);
            });
        });
    });

    // Interactive mini roadmap checklist inside hero preview
    const miniChecks = document.querySelectorAll(".lp-pane[data-pane='roadmap'] input[type='checkbox']");
    const miniPct = document.getElementById("lpMiniRoadPct");
    const miniBar = document.getElementById("lpMiniRoadBar");
    function updateMiniRoad() {
        const total = miniChecks.length;
        const done = Array.from(miniChecks).filter(function (c) { return c.checked; }).length;
        const pct = total ? Math.round((done / total) * 100) : 0;
        if (miniPct) miniPct.textContent = pct + "% done";
        if (miniBar) miniBar.style.width = pct + "%";
        miniChecks.forEach(function (c) {
            c.closest(".lp-check").classList.toggle("done", c.checked);
        });
    }
    miniChecks.forEach(function (c) { c.addEventListener("change", updateMiniRoad); });

    // Subtle animated ATS ring count-up on load
    const ringEl = document.getElementById("heroRing");
    const ringNum = document.getElementById("heroRingNum");
    if (ringEl && ringNum) {
        const target = 82;
        const circ = 301.59;
        ringEl.style.strokeDashoffset = String(circ);
        setTimeout(function () {
            ringEl.style.strokeDashoffset = String(circ - (circ * target) / 100);
        }, 120);
    }

    // Animated metric counters
    document.querySelectorAll("[data-count]").forEach(function (el) {
        const target = Number(el.dataset.count);
        const start = performance.now();
        const duration = 700;
        function tick(now) {
            const p = Math.min(1, (now - start) / duration);
            el.textContent = String(Math.round(target * (1 - Math.pow(1 - p, 3))));
            if (p < 1) requestAnimationFrame(tick);
        }
        requestAnimationFrame(tick);
    });

    // Interactive "How It Works" Stepper
    const steps = [
        {
            badge: "Step 1 of 4",
            width: "25%",
            title: "Build a LinkedIn-style career profile",
            desc: "Add your intro details, school history, work experience with Present role support, skill proficiency levels, and spoken languages using fast modal dialogs.",
            points: [
                "Live header preview and dynamic profile strength meter",
                "Add, edit, or delete entries anytime with modal forms",
                "Consistent across light and dark workspace modes"
            ],
            cta: "Try Profile Builder \u2192",
            href: "/profile"
        },
        {
            badge: "Step 2 of 4",
            width: "50%",
            title: "Upload your resume image for Ollama",
            desc: "Drop a clear PNG, JPG, JPEG, or WEBP resume image directly into the Resume Optimizer or Profile page with instant preview validation.",
            points: [
                "Built specifically for your Ollama vision model",
                "ATS score ring, keyword gaps, and formatting suggestions",
                "Sample job descriptions to benchmark keyword coverage"
            ],
            cta: "Open Resume Optimizer \u2192",
            href: "/resume"
        },
        {
            badge: "Step 3 of 4",
            width: "75%",
            title: "Enter the full-screen AI interview room",
            desc: "Click Mock Interview and the navigation menu disappears into a Zoom-style video call interface powered by Ollama (qwen3.5:4b).",
            points: [
                "Spoken casual intro followed by 3 resume-based questions",
                "Live webcam preview and browser speech-to-text transcript",
                "100-point rubric breakdown and spoken final feedback"
            ],
            cta: "Launch Interview Room \u2192",
            href: "/interview"
        },
        {
            badge: "Step 4 of 4",
            width: "100%",
            title: "Close skill gaps & explore opportunities",
            desc: "Check off tailored roadmap milestones, compare hiring velocity and salary bands, and browse curated job listings matching your skills.",
            points: [
                "Interactive career roadmaps across multiple tech tracks",
                "Side-by-side job search filters and saved shortlist",
                "Market demand charts and sample hiring companies"
            ],
            cta: "Get Started \u2192",
            href: "/login"
        }
    ];

    const stepBtns = document.querySelectorAll(".lp-step-btn");
    stepBtns.forEach(function (btn) {
        btn.addEventListener("click", function () {
            const idx = Number(btn.dataset.step);
            const s = steps[idx];
            stepBtns.forEach(function (b) {
                b.classList.toggle("active", b === btn);
                b.setAttribute("aria-selected", String(b === btn));
            });
            document.getElementById("lpStepBar").style.width = s.width;
            document.getElementById("lpStepBadge").textContent = s.badge;
            document.getElementById("lpStepTitle").textContent = s.title;
            document.getElementById("lpStepDesc").textContent = s.desc;
            const ul = document.getElementById("lpStepPoints");
            ul.innerHTML = "";
            s.points.forEach(function (pt) {
                const li = document.createElement("li");
                li.textContent = pt;
                ul.appendChild(li);
            });
            const cta = document.getElementById("lpStepCta");
            cta.textContent = s.cta;
            cta.href = s.href;
        });
    });

    // Interactive Career Track Explorer
    const tracks = {
        ai: {
            growth: "+24% YoY Demand",
            title: "AI / ML Engineer",
            desc: "Build, evaluate, and deploy machine learning models behind fast Python inference APIs.",
            salary: "6 \u2013 22 LPA",
            duration: "16 Weeks",
            skills: ["Python", "SQL & Pipelines", "PyTorch", "FastAPI", "Docker & MLOps"]
        },
        backend: {
            growth: "+16% YoY Demand",
            title: "Backend Developer (FastAPI)",
            desc: "Design resilient REST services, clean SQL schemas, authentication, and caching layers.",
            salary: "5 \u2013 19 LPA",
            duration: "12 Weeks",
            skills: ["Python", "FastAPI", "PostgreSQL", "Docker & CI/CD", "Redis"]
        },
        fullstack: {
            growth: "+19% YoY Demand",
            title: "Full-Stack Developer",
            desc: "Ship polished responsive interfaces connected cleanly to modern Python backends.",
            salary: "5 \u2013 18 LPA",
            duration: "14 Weeks",
            skills: ["HTML/CSS", "JavaScript", "TypeScript", "FastAPI", "Automated Testing"]
        },
        data: {
            growth: "+12% YoY Demand",
            title: "Data Analyst",
            desc: "Turn raw business data into executive KPI scorecards, experiments, and clear stories.",
            salary: "4 \u2013 13 LPA",
            duration: "10 Weeks",
            skills: ["SQL", "Excel Modeling", "Power BI / Tableau", "Pandas", "A/B Testing"]
        }
    };

    const trackPills = document.querySelectorAll(".lp-track-pill");
    const trackSkillsEl = document.getElementById("lpTrackSkills");
    function renderTrack(key) {
        const t = tracks[key];
        document.getElementById("lpTrackGrowth").textContent = t.growth;
        document.getElementById("lpTrackTitle").textContent = t.title;
        document.getElementById("lpTrackDesc").textContent = t.desc;
        document.getElementById("lpTrackSalary").textContent = t.salary;
        document.getElementById("lpTrackDuration").textContent = t.duration;
        trackSkillsEl.innerHTML = "";
        t.skills.forEach(function (s) {
            const span = document.createElement("span");
            span.className = "lp-chip";
            span.textContent = s;
            trackSkillsEl.appendChild(span);
        });
    }
    trackPills.forEach(function (pill) {
        pill.addEventListener("click", function () {
            trackPills.forEach(function (p) { p.classList.toggle("active", p === pill); });
            renderTrack(pill.dataset.track);
        });
    });
    renderTrack("ai");

    // FAQ Accordion
    document.querySelectorAll(".lp-faq-q").forEach(function (btn) {
        btn.addEventListener("click", function () {
            const item = btn.closest(".lp-faq-item");
            const isOpen = item.classList.toggle("open");
            btn.setAttribute("aria-expanded", String(isOpen));
        });
    });
})();
