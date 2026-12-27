(function () {
    let usersCache = [];
    let debounceTimer = null;

    const TAB_META = {
        overview: ["Overview", "Live snapshot of users, activity, and time spent"],
        users: ["Users", "Manage accounts, check activity, suspend, block emails, or delete"],
        notifications: ["Notifications", "Send alerts directly to users' notification bell"],
        activity: ["Activity & Time", "Real-time page visits and user actions across Job360"],
        blocked: ["Blocked Emails", "Prevent blocked emails from signing in or registering"],
    };

    const modals = {
        activity: new bootstrap.Modal(document.getElementById("activityModal")),
        notify: new bootstrap.Modal(document.getElementById("notifyModal")),
        suspend: new bootstrap.Modal(document.getElementById("suspendModal")),
        del: new bootstrap.Modal(document.getElementById("deleteModal")),
    };

    function toast(msg, variant) {
        const stack = document.getElementById("toastStack");
        const bg =
            variant === "success" ? "text-bg-success"
            : variant === "error" ? "text-bg-danger"
            : variant === "warning" ? "text-bg-warning"
            : "text-bg-primary";
        const el = document.createElement("div");
        el.className = `toast align-items-center border-0 ${bg}`;
        el.setAttribute("role", "status");
        el.innerHTML = `<div class="d-flex"><div class="toast-body fw-medium"></div><button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button></div>`;
        el.querySelector(".toast-body").textContent = msg;
        stack.appendChild(el);
        const bsToast = new bootstrap.Toast(el, { delay: 3200 });
        el.addEventListener("hidden.bs.toast", () => el.remove());
        bsToast.show();
    }

    async function api(url, opts) {
        const res = await fetch(url, opts);
        if (res.status === 401) {
            window.location.href = "/login";
            throw new Error("Session expired.");
        }
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.detail || "Request failed.");
        return data;
    }

    function fmtTime(iso) {
        if (!iso) return "\u2014";
        const d = new Date(iso);
        if (Number.isNaN(d.getTime())) return iso.replace("T", " ").slice(0, 16);
        return d.toLocaleString([], { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
    }

    function initials(name) {
        const p = String(name || "?").trim().split(/\s+/).filter(Boolean);
        return p.length <= 1 ? (p[0] || "?").slice(0, 2).toUpperCase() : (p[0][0] + p[1][0]).toUpperCase();
    }

    // Theme toggle
    const themeBtn = document.getElementById("themeToggleBtn");
    function applyTheme(t) {
        document.documentElement.setAttribute("data-bs-theme", t);
        const isDark = t === "dark";
        themeBtn.innerHTML = isDark
            ? '<i class="bi bi-sun me-1"></i><span>Light</span>'
            : '<i class="bi bi-moon-stars me-1"></i><span>Dark</span>';
    }
    applyTheme(document.documentElement.getAttribute("data-bs-theme") || "dark");
    themeBtn.addEventListener("click", () => {
        const next = document.documentElement.getAttribute("data-bs-theme") === "dark" ? "light" : "dark";
        try { localStorage.setItem("job360-admin-nf-theme", next); } catch (e) {}
        applyTheme(next);
    });

    // Tab switching (syncs desktop sidebar & mobile offcanvas)
    function switchTab(name) {
        document.querySelectorAll(".ad-nav-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === name));
        document.querySelectorAll(".ad-panel").forEach((p) => p.classList.toggle("active", p.dataset.panel === name));
        const meta = TAB_META[name] || TAB_META.overview;
        document.getElementById("pageTitle").textContent = meta[0];
        document.getElementById("pageSub").textContent = meta[1];
    }
    document.querySelectorAll(".ad-nav-btn").forEach((b) => b.addEventListener("click", () => switchTab(b.dataset.tab)));

    async function loadOverview() {
        const d = await api("/api/admin/overview");
        document.getElementById("kpiTotalUsers").textContent = String(d.total_users);
        document.getElementById("kpiActiveNow").textContent = `${d.active_now} online now`;
        document.getElementById("kpiSuspended").textContent = String(d.suspended_users);
        document.getElementById("kpiBlocked").textContent = String(d.blocked_emails);
        document.getElementById("kpiTotalTime").textContent = d.total_time_formatted;
        document.getElementById("kpiTodayTime").textContent = `${d.today_time_formatted} today`;
        document.getElementById("kpiSentNotifs").textContent = String(d.sent_notifications);
        const navUsersCount = document.getElementById("navUsersCount");
        if (navUsersCount) navUsersCount.textContent = String(d.total_users);
        const navBlockedCount = document.getElementById("navBlockedCount");
        if (navBlockedCount) navBlockedCount.textContent = String(d.blocked_emails);

        const topEl = document.getElementById("topUsersList");
        topEl.innerHTML = "";
        const maxS = Math.max(1, ...(d.top_users || []).map((u) => u.total_seconds));
        if (!d.top_users.length) {
            topEl.innerHTML = '<div class="text-center text-body-secondary py-4 small">No user sessions tracked yet.</div>';
        } else {
            d.top_users.forEach((u) => {
                const pct = u.total_seconds ? Math.max(5, Math.round((u.total_seconds / maxS) * 100)) : 0;
                const row = document.createElement("div");
                row.className = "mb-3";
                row.innerHTML = `<div class="d-flex justify-content-between small mb-1"><span class="fw-medium text-truncate me-2"></span><strong class="text-nowrap">${u.total_formatted}</strong></div><div class="progress" style="height: 8px;"><div class="progress-bar bg-primary" style="width:${pct}%"></div></div>`;
                row.querySelector("span").textContent = `${u.name} (${u.email})`;
                topEl.appendChild(row);
            });
        }

        const feedEl = document.getElementById("overviewActivityList");
        feedEl.innerHTML = "";
        if (!d.recent_activity.length) {
            feedEl.innerHTML = '<div class="text-center text-body-secondary py-4 small">No user activity logged yet.</div>';
        } else {
            d.recent_activity.forEach((a) => {
                const item = document.createElement("div");
                item.className = "list-group-item d-flex justify-content-between align-items-start gap-2 px-4 py-3";
                const left = document.createElement("div");
                const t = document.createElement("div");
                t.className = "fw-semibold small";
                t.textContent = `${a.name} \u2014 ${a.action}`;
                const s = document.createElement("div");
                s.className = "text-body-secondary";
                s.style.fontSize = "0.78rem";
                s.textContent = a.email;
                left.append(t, s);
                const sm = document.createElement("small");
                sm.className = "text-body-secondary text-nowrap";
                sm.textContent = fmtTime(a.created_at);
                item.append(left, sm);
                feedEl.appendChild(item);
            });
        }
    }

    async function loadUsers() {
        const q = document.getElementById("userSearch").value.trim();
        const st = document.getElementById("userStatusFilter").value;
        const d = await api(`/api/admin/users?q=${encodeURIComponent(q)}&status=${encodeURIComponent(st)}`);
        const tbody = document.getElementById("usersTableBody");
        tbody.innerHTML = "";

        if (!q && st === "all") {
            usersCache = d.users;
            const sel = document.getElementById("notifUserSelect");
            sel.innerHTML = "";
            usersCache.forEach((u) => {
                const opt = document.createElement("option");
                opt.value = String(u.user_id);
                opt.textContent = `${u.name} (${u.email})`;
                sel.appendChild(opt);
            });
        }

        if (!d.users.length) {
            tbody.innerHTML = '<tr><td colspan="5" class="text-center text-body-secondary py-4 small">No users match this filter.</td></tr>';
            return;
        }

        d.users.forEach((u) => {
            const tr = document.createElement("tr");

            const tdUser = document.createElement("td");
            tdUser.className = "ps-4";
            tdUser.innerHTML = '<div class="d-flex align-items-center gap-2"><span class="ad-avatar"></span><div><div class="fw-semibold small"></div><div class="text-body-secondary" style="font-size:0.78rem"></div></div></div>';
            tdUser.querySelector(".ad-avatar").textContent = initials(u.name);
            tdUser.querySelector(".fw-semibold").textContent = u.name;
            tdUser.querySelector(".text-body-secondary").textContent = u.email;

            const tdSt = document.createElement("td");
            const b = document.createElement("span");
            const badgeCls =
                u.status === "blocked" ? "text-bg-danger"
                : u.status === "suspended" ? "text-bg-warning"
                : u.is_online ? "text-bg-success"
                : "bg-success-subtle text-success";
            b.className = `badge rounded-pill ${badgeCls}`;
            b.textContent =
                u.status === "blocked" ? "Email Blocked"
                : u.status === "suspended" ? "Suspended"
                : u.is_online ? "Online"
                : "Active";
            tdSt.appendChild(b);

            const tdTime = document.createElement("td");
            tdTime.innerHTML = '<div class="fw-semibold small"></div><div class="text-body-secondary" style="font-size:0.78rem"></div>';
            tdTime.querySelector(".fw-semibold").textContent = u.total_formatted;
            tdTime.querySelector(".text-body-secondary").textContent = `${u.today_formatted} today`;

            const tdSeen = document.createElement("td");
            tdSeen.innerHTML = '<div class="fw-semibold small"></div><div class="text-body-secondary" style="font-size:0.78rem"></div>';
            tdSeen.querySelector(".fw-semibold").textContent = `${u.login_count} login${u.login_count === 1 ? "" : "s"}`;
            tdSeen.querySelector(".text-body-secondary").textContent = u.last_seen_at ? fmtTime(u.last_seen_at) : "Never seen";

            const tdAct = document.createElement("td");
            tdAct.className = "text-end pe-4";
            const wrap = document.createElement("div");
            wrap.className = "d-inline-flex flex-wrap gap-1 justify-content-end";

            const mkBtn = (cls, icon, label, handler) => {
                const btn = document.createElement("button");
                btn.type = "button";
                btn.className = `btn btn-sm ${cls}`;
                btn.title = label;
                btn.innerHTML = `<i class="bi ${icon} me-1"></i>${label}`;
                btn.addEventListener("click", handler);
                return btn;
            };

            wrap.appendChild(mkBtn("btn-outline-secondary", "bi-activity", "Activity", () => showUserActivity(u.user_id)));
            wrap.appendChild(mkBtn("btn-outline-primary", "bi-bell", "Notify", () => {
                document.getElementById("qNotifUserId").value = String(u.user_id);
                document.getElementById("qNotifHead").textContent = `Notify ${u.name}`;
                document.getElementById("qNotifTitle").value = "";
                document.getElementById("qNotifMessage").value = "";
                modals.notify.show();
            }));
            wrap.appendChild(mkBtn(
                u.is_suspended ? "btn-outline-success" : "btn-outline-warning",
                u.is_suspended ? "bi-play-circle" : "bi-pause-circle",
                u.is_suspended ? "Unsuspend" : "Suspend",
                async () => {
                    if (u.is_suspended) {
                        try {
                            await api(`/api/admin/users/${u.user_id}/suspend`, {
                                method: "POST",
                                headers: { "Content-Type": "application/json" },
                                body: JSON.stringify({ suspended: false, reason: "" }),
                            });
                            toast(`${u.name} unsuspended.`, "success");
                            refreshAll();
                        } catch (e) { toast(e.message, "error"); }
                    } else {
                        document.getElementById("susUserId").value = String(u.user_id);
                        document.getElementById("susHead").textContent = `Suspend ${u.name}`;
                        document.getElementById("susDesc").textContent = `${u.email} will immediately lose access to their account and all features.`;
                        document.getElementById("susReason").value = "";
                        modals.suspend.show();
                    }
                }
            ));
            wrap.appendChild(mkBtn(
                "btn-outline-dark",
                u.is_blocked ? "bi-unlock" : "bi-slash-circle",
                u.is_blocked ? "Unblock" : "Block",
                async () => {
                    try {
                        if (u.is_blocked) {
                            await api(`/api/admin/blocked-emails?email=${encodeURIComponent(u.email)}`, { method: "DELETE" });
                            toast(`Unblocked ${u.email}.`, "success");
                        } else {
                            await api("/api/admin/blocked-emails", {
                                method: "POST",
                                headers: { "Content-Type": "application/json" },
                                body: JSON.stringify({ email: u.email, reason: "Blocked by admin" }),
                            });
                            toast(`Blocked ${u.email}.`, "warning");
                        }
                        refreshAll();
                    } catch (e) { toast(e.message, "error"); }
                }
            ));
            wrap.appendChild(mkBtn("btn-outline-danger", "bi-trash", "Delete", () => {
                document.getElementById("delUserId").value = String(u.user_id);
                document.getElementById("delDesc").textContent = `Permanently delete ${u.name} (${u.email}) and all saved data?`;
                document.getElementById("delAlsoBlock").checked = false;
                document.getElementById("delReason").value = "";
                modals.del.show();
            }));

            tdAct.appendChild(wrap);
            tr.append(tdUser, tdSt, tdTime, tdSeen, tdAct);
            tbody.appendChild(tr);
        });
    }

    async function showUserActivity(uid) {
        try {
            const d = await api(`/api/admin/users/${uid}`);
            const u = d.user;
            document.getElementById("actModalTitle").textContent = u.name;
            document.getElementById("actModalSub").textContent = `${u.email} \u00B7 Status: ${u.status}`;
            const body = document.getElementById("actModalBody");
            body.innerHTML = "";

            const row = document.createElement("div");
            row.className = "row g-2 mb-3";
            [
                ["Total Time", u.total_formatted],
                ["Today", u.today_formatted],
                ["Logins", String(u.login_count)],
                ["Agent Jobs", String(u.saved_jobs_count)],
            ].forEach(([k, v]) => {
                const col = document.createElement("div");
                col.className = "col-6 col-sm-3";
                col.innerHTML = `<div class="border rounded-3 p-2 bg-body-tertiary text-center"><div class="small text-body-secondary">${k}</div><div class="fw-bold"></div></div>`;
                col.querySelector(".fw-bold").textContent = v;
                row.appendChild(col);
            });
            body.appendChild(row);

            const heading = document.createElement("h6");
            heading.className = "fw-bold mb-2";
            heading.textContent = "Recent Activity Timeline";
            body.appendChild(heading);

            const list = document.createElement("div");
            list.className = "list-group";
            if (!d.activity.length) {
                list.innerHTML = '<div class="list-group-item text-center text-body-secondary small py-4">No activity recorded yet.</div>';
            } else {
                d.activity.forEach((a) => {
                    const item = document.createElement("div");
                    item.className = "list-group-item d-flex justify-content-between align-items-start gap-2";
                    const left = document.createElement("div");
                    const t = document.createElement("div");
                    t.className = "fw-semibold small";
                    t.textContent = a.action;
                    const s = document.createElement("div");
                    s.className = "text-body-secondary";
                    s.style.fontSize = "0.78rem";
                    s.textContent = a.page_path || "";
                    left.append(t, s);
                    const sm = document.createElement("small");
                    sm.className = "text-body-secondary text-nowrap";
                    sm.textContent = fmtTime(a.created_at);
                    item.append(left, sm);
                    list.appendChild(item);
                });
            }
            body.appendChild(list);
            modals.activity.show();
        } catch (e) { toast(e.message, "error"); }
    }

    async function loadNotifications() {
        const d = await api("/api/admin/notifications");
        const el = document.getElementById("sentNotifsList");
        el.innerHTML = "";
        if (!d.items.length) {
            el.innerHTML = '<div class="text-center text-body-secondary py-4 small">No notifications sent yet.</div>';
            return;
        }
        d.items.forEach((n) => {
            const sevCls =
                n.severity === "danger" ? "text-bg-danger"
                : n.severity === "warning" ? "text-bg-warning"
                : n.severity === "success" ? "text-bg-success"
                : "text-bg-primary";
            const item = document.createElement("div");
            item.className = "list-group-item d-flex justify-content-between align-items-start gap-3 px-4 py-3";
            const left = document.createElement("div");
            const t = document.createElement("div");
            t.className = "fw-semibold small";
            t.textContent = n.title;
            const p = document.createElement("div");
            p.className = "small text-body-secondary mt-1";
            p.textContent = `${n.name} (${n.email}) \u2014 ${n.message}`;
            const meta = document.createElement("div");
            meta.className = "d-flex gap-1 mt-2";
            meta.innerHTML = `<span class="badge ${sevCls}">${n.severity}</span><span class="badge ${n.is_read ? "bg-success-subtle text-success" : "bg-secondary-subtle text-secondary"}">${n.is_read ? "Read" : "Unread"}</span>`;
            left.append(t, p, meta);

            const right = document.createElement("div");
            right.className = "d-flex flex-column align-items-end gap-1";
            const sm = document.createElement("small");
            sm.className = "text-body-secondary text-nowrap";
            sm.textContent = fmtTime(n.created_at);
            const del = document.createElement("button");
            del.type = "button";
            del.className = "btn btn-sm btn-link text-danger text-decoration-none p-0";
            del.textContent = "Delete";
            del.addEventListener("click", async () => {
                try {
                    await api(`/api/admin/notifications/${n.notif_id}`, { method: "DELETE" });
                    loadNotifications();
                    loadOverview();
                } catch (e) { toast(e.message, "error"); }
            });
            right.append(sm, del);
            item.append(left, right);
            el.appendChild(item);
        });
    }

    async function loadActivity() {
        const q = document.getElementById("activitySearch").value.trim();
        const d = await api(`/api/admin/activity?q=${encodeURIComponent(q)}&limit=150`);
        const tbody = document.getElementById("activityTableBody");
        tbody.innerHTML = "";
        if (!d.items.length) {
            tbody.innerHTML = '<tr><td colspan="4" class="text-center text-body-secondary py-4 small">No activity logs found.</td></tr>';
            return;
        }
        d.items.forEach((a) => {
            const tr = document.createElement("tr");
            tr.innerHTML = '<td class="ps-4"><div class="fw-semibold small"></div><div class="text-body-secondary" style="font-size:0.78rem"></div></td><td class="small"></td><td class="small text-body-secondary"></td><td class="small text-body-secondary pe-4 text-nowrap"></td>';
            tr.querySelector(".fw-semibold").textContent = a.name;
            tr.querySelector(".text-body-secondary").textContent = a.email;
            const tds = tr.querySelectorAll("td");
            tds[1].textContent = a.action;
            tds[2].textContent = a.page_path || "\u2014";
            tds[3].textContent = fmtTime(a.created_at);
            tbody.appendChild(tr);
        });
    }

    async function loadBlocked() {
        const d = await api("/api/admin/blocked-emails");
        const el = document.getElementById("blockedList");
        el.innerHTML = "";
        if (!d.items.length) {
            el.innerHTML = '<div class="text-center text-body-secondary py-4 small">No blocked email addresses.</div>';
            return;
        }
        d.items.forEach((b) => {
            const item = document.createElement("div");
            item.className = "list-group-item d-flex justify-content-between align-items-center gap-3 px-4 py-3";
            const left = document.createElement("div");
            const t = document.createElement("div");
            t.className = "fw-semibold small";
            t.textContent = b.email;
            const p = document.createElement("div");
            p.className = "text-body-secondary";
            p.style.fontSize = "0.78rem";
            p.textContent = `${b.reason || "Blocked by administrator"} \u00B7 ${fmtTime(b.blocked_at)}`;
            left.append(t, p);

            const ub = document.createElement("button");
            ub.type = "button";
            ub.className = "btn btn-sm btn-outline-success";
            ub.innerHTML = '<i class="bi bi-unlock me-1"></i>Unblock';
            ub.addEventListener("click", async () => {
                try {
                    await api(`/api/admin/blocked-emails?email=${encodeURIComponent(b.email)}`, { method: "DELETE" });
                    toast(`Unblocked ${b.email}.`, "success");
                    refreshAll();
                } catch (e) { toast(e.message, "error"); }
            });
            item.append(left, ub);
            el.appendChild(item);
        });
    }

    async function loadEmailStatus() {
        const badge = document.getElementById("emailStatusBadge");
        if (!badge) return;
        try {
            const d = await api("/api/admin/email-status");
            if (d.configured) {
                badge.className = "badge bg-success-subtle text-success";
                badge.textContent = `Email ready (${d.sender})`;
            } else {
                badge.className = "badge bg-warning-subtle text-warning";
                badge.textContent = "App Password needed";
                badge.title = `Add SMTP_PASSWORD to Admin_side/.env to send from ${d.sender}`;
            }
        } catch (e) {}
    }

    async function refreshAll() {
        try {
            await Promise.all([loadOverview(), loadUsers(), loadNotifications(), loadActivity(), loadBlocked(), loadEmailStatus()]);
        } catch (e) { toast(e.message, "error"); }
    }

    document.getElementById("userStatusFilter").addEventListener("change", loadUsers);
    document.getElementById("userSearch").addEventListener("input", () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(loadUsers, 200);
    });
    document.getElementById("activitySearch").addEventListener("input", () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(loadActivity, 200);
    });
    document.getElementById("notifBroadcast").addEventListener("change", (e) => {
        document.getElementById("notifUserField").classList.toggle("d-none", e.target.checked);
    });

    function reportSendResult(d) {
        let msg = `Sent ${d.sent_count} in-app notification(s).`;
        let variant = "success";
        if (d.email_result) {
            if (d.email_result.sent > 0 && !d.email_result.error) {
                msg += ` Email sent to ${d.email_result.sent} address(es)!`;
            } else if (d.email_result.error) {
                msg += ` Email warning: ${d.email_result.error}`;
                variant = "warning";
            }
        }
        toast(msg, variant);
    }

    document.getElementById("sendNotifForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const broadcast = document.getElementById("notifBroadcast").checked;
        const sendEmail = document.getElementById("notifSendEmail").checked;
        try {
            const d = await api("/api/admin/notifications", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    title: document.getElementById("notifTitle").value.trim(),
                    message: document.getElementById("notifMessage").value.trim(),
                    severity: document.getElementById("notifSeverity").value,
                    user_id: broadcast ? null : Number(document.getElementById("notifUserSelect").value),
                    broadcast,
                    send_email: sendEmail,
                }),
            });
            reportSendResult(d);
            document.getElementById("notifTitle").value = "";
            document.getElementById("notifMessage").value = "";
            loadNotifications();
            loadOverview();
        } catch (ex) { toast(ex.message, "error"); }
    });

    document.getElementById("quickNotifForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const sendEmail = document.getElementById("qNotifSendEmail").checked;
        try {
            const d = await api("/api/admin/notifications", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    user_id: Number(document.getElementById("qNotifUserId").value),
                    title: document.getElementById("qNotifTitle").value.trim(),
                    message: document.getElementById("qNotifMessage").value.trim(),
                    severity: document.getElementById("qNotifSeverity").value,
                    broadcast: false,
                    send_email: sendEmail,
                }),
            });
            modals.notify.hide();
            reportSendResult(d);
            loadNotifications();
            loadOverview();
        } catch (ex) { toast(ex.message, "error"); }
    });

    document.getElementById("suspendForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const uid = Number(document.getElementById("susUserId").value);
        try {
            await api(`/api/admin/users/${uid}/suspend`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    suspended: true,
                    reason: document.getElementById("susReason").value.trim(),
                }),
            });
            modals.suspend.hide();
            toast("User account suspended.", "warning");
            refreshAll();
        } catch (ex) { toast(ex.message, "error"); }
    });

    document.getElementById("deleteForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const uid = Number(document.getElementById("delUserId").value);
        try {
            const d = await api(`/api/admin/users/${uid}`, {
                method: "DELETE",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    block_email: document.getElementById("delAlsoBlock").checked,
                    reason: document.getElementById("delReason").value.trim(),
                }),
            });
            modals.del.hide();
            toast(`Deleted account ${d.deleted_email}.`, "success");
            refreshAll();
        } catch (ex) { toast(ex.message, "error"); }
    });

    document.getElementById("blockEmailForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const d = await api("/api/admin/blocked-emails", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    email: document.getElementById("blockEmailInput").value.trim(),
                    reason: document.getElementById("blockReasonInput").value.trim(),
                }),
            });
            document.getElementById("blockEmailInput").value = "";
            document.getElementById("blockReasonInput").value = "";
            toast(`Blocked ${d.item.email}.`, "warning");
            refreshAll();
        } catch (ex) { toast(ex.message, "error"); }
    });

    refreshAll();
})();
