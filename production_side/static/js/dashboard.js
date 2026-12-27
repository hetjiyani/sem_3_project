/* =========================================
   JOB360 - GLOBAL INTERACTIONS & THEME
   ========================================= */

(function () {
    const MOON_ICON =
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"></path></svg>';
    const SUN_ICON =
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
        '<circle cx="12" cy="12" r="5"></circle>' +
        '<line x1="12" y1="1" x2="12" y2="3"></line><line x1="12" y1="21" x2="12" y2="23"></line>' +
        '<line x1="4.22" y1="4.22" x2="5.64" y2="5.64"></line><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"></line>' +
        '<line x1="1" y1="12" x2="3" y2="12"></line><line x1="21" y1="12" x2="23" y2="12"></line>' +
        '<line x1="4.22" y1="19.78" x2="5.64" y2="18.36"></line><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"></line></svg>';

    const THEME_KEY = "job360-cinema-theme";

    function getSavedTheme() {
        try {
            return localStorage.getItem(THEME_KEY) || "dark";
        } catch (e) {
            return "dark";
        }
    }

    function updateThemeButtons(theme) {
        document.querySelectorAll(".theme-toggle").forEach(function (btn) {
            const icon = btn.querySelector(".theme-toggle-icon");
            const label = btn.querySelector(".theme-toggle-label");
            const isDark = theme === "dark";
            if (icon) icon.innerHTML = isDark ? SUN_ICON : MOON_ICON;
            if (label) label.textContent = isDark ? "Light Mode" : "Dark Mode";
            btn.setAttribute("aria-label", isDark ? "Switch to light mode" : "Switch to dark mode");
        });
    }

    function applyTheme(theme) {
        const mode = theme === "light" ? "light" : "dark";
        document.documentElement.setAttribute("data-theme", mode);
        document.documentElement.setAttribute("data-bs-theme", mode);
        updateThemeButtons(mode);
    }

    function toggleTheme() {
        const current = document.documentElement.getAttribute("data-theme") || "dark";
        const next = current === "dark" ? "light" : "dark";
        try {
            localStorage.setItem(THEME_KEY, next);
        } catch (e) {}
        applyTheme(next);
    }

    window.updateTopbarProfile = function (profile) {
        if (!profile || typeof profile !== "object") return;
        const nameEl = document.getElementById("navProfileName");
        const subEl = document.getElementById("navProfileSubtitle");
        const avatarEl = document.getElementById("navProfileAvatar");

        const email = String(profile.email || "").trim();
        const fullName = String(profile.full_name || "").trim();
        const headline = String(profile.professional_headline || "").trim();

        if (nameEl) {
            nameEl.textContent = fullName || (email.includes("@") ? email.split("@")[0] : email) || "My Profile";
        }
        if (subEl) {
            subEl.textContent = headline || email || "Job360 Member";
        }
        if (avatarEl && profile.profile_image_path) {
            const sep = profile.profile_image_path.includes("?") ? "&" : "?";
            avatarEl.src = profile.profile_image_path + sep + "t=" + Date.now();
        }
    };

    window.showToast = function (message, type) {
        let stack = document.getElementById("toastStack");
        if (!stack) {
            stack = document.createElement("div");
            stack.id = "toastStack";
            stack.className = "toast-stack";
            document.body.appendChild(stack);
        }
        const toast = document.createElement("div");
        toast.className = "toast-msg" + (type ? " " + type : "");
        toast.textContent = message;
        stack.appendChild(toast);
        setTimeout(function () {
            toast.style.opacity = "0";
            toast.style.transition = "opacity 0.25s ease";
            setTimeout(function () {
                toast.remove();
            }, 260);
        }, 3200);
    };

    document.addEventListener("DOMContentLoaded", function () {
        applyTheme(getSavedTheme());

        document.querySelectorAll(".theme-toggle").forEach(function (btn) {
            btn.addEventListener("click", function (event) {
                event.preventDefault();
                toggleTheme();
            });
        });

        const sidebar = document.getElementById("appSidebar");
        const overlay = document.getElementById("sidebarOverlay");
        const openBtn = document.getElementById("mobileMenuBtn");
        const closeBtn = document.getElementById("sidebarCloseBtn");

        function setSidebar(open) {
            if (!sidebar) return;
            sidebar.classList.toggle("open", open);
            if (overlay) overlay.classList.toggle("open", open);
        }

        if (openBtn) openBtn.addEventListener("click", function () { setSidebar(true); });
        if (closeBtn) closeBtn.addEventListener("click", function () { setSidebar(false); });
        if (overlay) overlay.addEventListener("click", function () { setSidebar(false); });

        const notifBtn = document.getElementById("notificationBtn");
        const notifMenu = document.getElementById("notificationMenu");
        const notifDot = document.getElementById("notificationDot");
        const notifCountBadge = document.getElementById("notifCountBadge");
        const notifList = document.getElementById("notifList");
        const notifMarkAllBtn = document.getElementById("notifMarkAllBtn");
        let lastUnreadSeen = null;

        window.refreshAgentNotifications = async function (notifyOnIncrease) {
            if (!notifList) return;
            try {
                const res = await fetch("/api/agent/notifications?limit=8");
                if (!res.ok) return;
                const data = await res.json();
                const unread = Number(data.unread_count || 0);
                const items = Array.isArray(data.items) ? data.items : [];

                if (notifDot) notifDot.classList.toggle("hidden", unread <= 0);
                if (notifCountBadge) {
                    notifCountBadge.textContent = unread + " new";
                    notifCountBadge.className = "badge-soft " + (unread > 0 ? "badge-primary" : "badge-neutral");
                }
                if (notifMarkAllBtn) notifMarkAllBtn.style.visibility = unread > 0 ? "visible" : "hidden";

                notifList.innerHTML = "";
                if (!data.authenticated) {
                    const row = document.createElement("div");
                    row.className = "notification-item";
                    const div = document.createElement("div");
                    const sm = document.createElement("small");
                    sm.textContent = "Sign in to receive AI Agent LinkedIn alerts.";
                    div.appendChild(sm);
                    row.appendChild(div);
                    notifList.appendChild(row);
                } else if (!items.length) {
                    const row = document.createElement("div");
                    row.className = "notification-item";
                    const div = document.createElement("div");
                    const sm = document.createElement("small");
                    sm.textContent = "No LinkedIn opportunity alerts yet.";
                    div.appendChild(sm);
                    row.appendChild(div);
                    notifList.appendChild(row);
                } else {
                    items.forEach(function (n) {
                        const isAdmin = n.source === "admin";
                        const row = document.createElement(n.job_url ? "a" : "div");
                        row.className = "notification-item";
                        row.style.cursor = "pointer";
                        if (n.job_url) {
                            row.href = n.job_url;
                            row.target = "_blank";
                            row.rel = "noopener noreferrer";
                        }
                        if (!n.is_read) {
                            const dot = document.createElement("span");
                            dot.className = "notification-bullet";
                            if (isAdmin) {
                                dot.style.background =
                                    n.severity === "danger" ? "#dc2626"
                                    : n.severity === "warning" ? "#d97706"
                                    : n.severity === "success" ? "#16a34a"
                                    : "#3b82f6";
                            }
                            row.appendChild(dot);
                        }
                        const body = document.createElement("div");
                        const title = document.createElement("strong");
                        title.textContent = isAdmin ? "[Admin] " + n.job_title : n.job_title;
                        const sub = document.createElement("small");
                        sub.textContent = isAdmin
                            ? (n.message || "")
                            : [n.company_name, n.location].filter(Boolean).join(" \u00B7 ");
                        body.append(title, sub);
                        row.appendChild(body);
                        row.addEventListener("click", function () {
                            if (!n.is_read) {
                                const endpoint = isAdmin
                                    ? "/api/notifications/admin/" + n.notif_id + "/read"
                                    : "/api/agent/notifications/" + n.notification_id + "/read";
                                fetch(endpoint, { method: "POST" })
                                    .then(function () { window.refreshAgentNotifications(false); })
                                    .catch(function () {});
                            }
                        });
                        notifList.appendChild(row);
                    });
                }

                if (notifyOnIncrease && lastUnreadSeen !== null && unread > lastUnreadSeen) {
                    const diff = unread - lastUnreadSeen;
                    window.showToast(
                        diff + " new LinkedIn opportunit" + (diff === 1 ? "y" : "ies") + " found by AI Agent!",
                        "success"
                    );
                }
                lastUnreadSeen = unread;
            } catch (e) {}
        };

        if (notifMarkAllBtn) {
            notifMarkAllBtn.addEventListener("click", function (e) {
                e.stopPropagation();
                fetch("/api/agent/notifications/read-all", { method: "POST" })
                    .then(function () { window.refreshAgentNotifications(false); })
                    .catch(function () {});
            });
        }

        if (notifBtn && notifMenu) {
            notifBtn.addEventListener("click", function (e) {
                e.stopPropagation();
                const isOpen = notifMenu.classList.toggle("open");
                notifBtn.setAttribute("aria-expanded", String(isOpen));
                if (isOpen && window.JOB360_AUTHENTICATED) window.refreshAgentNotifications(false);
            });
            document.addEventListener("click", function (e) {
                if (!notifMenu.contains(e.target) && e.target !== notifBtn) {
                    notifMenu.classList.remove("open");
                    notifBtn.setAttribute("aria-expanded", "false");
                }
            });
            if (window.JOB360_AUTHENTICATED) {
                window.refreshAgentNotifications(false);
                setInterval(function () {
                    if (!document.hidden && window.JOB360_AUTHENTICATED) window.refreshAgentNotifications(true);
                }, 60000);

                // Activity & time-spent tracking (30s heartbeat)
                const sendBeat = function (seconds, logVisit) {
                    fetch("/api/activity/heartbeat", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                            page: window.location.pathname,
                            seconds: seconds,
                            log_visit: Boolean(logVisit),
                        }),
                    }).then(function (res) {
                        if (res.status === 403 || res.status === 401) {
                            window.location.reload();
                        }
                    }).catch(function () {});
                };
                sendBeat(0, true);
                setInterval(function () {
                    if (!document.hidden && window.JOB360_AUTHENTICATED) sendBeat(30, false);
                }, 30000);
            }
        }

        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape") {
                setSidebar(false);
                if (notifMenu) {
                    notifMenu.classList.remove("open");
                    if (notifBtn) notifBtn.setAttribute("aria-expanded", "false");
                }
            }
        });
    });
})();
