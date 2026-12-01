/*
 * Clearview Theme for FreeScout: layout tweaks CSS can't make on its own.
 *
 * Everything here only rearranges or labels what FreeScout already shows;
 * it adds no new features and sends nothing anywhere. Each step is wrapped
 * so a failure in one can't stop the page (or the other steps) working.
 * The module doesn't load this file at all while the kill switch is on.
 */
(function () {
    'use strict';

    // FreeScout prints our settings (window.ctThemeConfig) after this file,
    // so wait for the page to finish loading before starting.
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', start);
    } else {
        start();
    }

    function start() {

    var body = document.body;
    if (!body || !body.classList.contains('ct-theme')) {
        return;
    }

    var cfg = window.ctThemeConfig || {};

    function safe(fn) {
        try {
            fn();
        } catch (e) {
            if (window.console && console.warn) {
                console.warn('[Clearview Theme]', e);
            }
        }
    }

    function text(el) {
        return el ? (el.textContent || '').replace(/ /g, ' ').replace(/\s+/g, ' ').trim() : '';
    }

    function tooltipTitle(el) {
        return el ? (el.getAttribute('aria-label') || el.getAttribute('data-original-title') || el.getAttribute('title') || '') : '';
    }

    /* 1. Company name next to the logo ------------------------------------ */
    safe(function () {
        var brand = document.querySelector('.navbar-brand');
        if (!brand || brand.id === 'navbar-back' || !cfg.brand || brand.querySelector('.ct-brand-name')) {
            return;
        }
        var name = document.createElement('span');
        name.className = 'ct-brand-name';
        name.textContent = cfg.brand;
        brand.appendChild(name);
    });

    /* 2. Search box in the top bar ---------------------------------------- */
    safe(function () {
        var original = document.querySelector('.form-nav-search');
        var right = document.querySelector('.navbar-right');
        var trigger = document.getElementById('search-dt');
        if (!original || !right || !trigger || document.querySelector('.ct-search')) {
            return;
        }

        var button = original.querySelector('button');
        var label = text(button) || 'Search';

        var form = document.createElement('form');
        form.className = 'ct-search';
        form.setAttribute('role', 'search');
        form.setAttribute('method', 'get');
        form.setAttribute('action', original.getAttribute('action'));
        if (original.getAttribute('target')) {
            form.setAttribute('target', original.getAttribute('target'));
        }

        var icon = document.createElement('i');
        icon.className = 'glyphicon glyphicon-search';
        icon.setAttribute('aria-hidden', 'true');

        var input = document.createElement('input');
        input.type = 'search';
        input.name = 'q';
        input.autocomplete = 'off';
        input.placeholder = label + '…';
        input.setAttribute('aria-label', label);
        try {
            var current = new URLSearchParams(window.location.search).get('q');
            if (current) {
                input.value = current;
            }
        } catch (e) { /* old browser: leave empty */ }

        var isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent || '');
        var kbd = document.createElement('kbd');
        kbd.className = 'ct-kbd';
        kbd.textContent = isMac ? '⌘K' : 'Ctrl K';

        form.appendChild(icon);
        form.appendChild(input);
        form.appendChild(kbd);

        var item = document.createElement('li');
        item.className = 'ct-search-item';
        item.appendChild(form);

        // Keep FreeScout's quick links ("My open conversations"...) under the box.
        var links = original.closest('.dropdown-menu');
        if (links) {
            var menu = document.createElement('ul');
            menu.className = 'ct-search-menu';
            Array.prototype.forEach.call(links.children, function (li) {
                if (!li.querySelector('form') && li.querySelector('a')) {
                    menu.appendChild(li.cloneNode(true));
                }
            });
            if (menu.children.length) {
                item.appendChild(menu);
            }
        }

        right.insertBefore(item, right.firstChild);

        var legacy = trigger.closest('li');
        if (legacy) {
            legacy.classList.add('ct-search-legacy');
        }
        body.classList.add('ct-has-search');

        // Ctrl/Cmd+K focuses the box, but never while typing somewhere else
        // (Ctrl+K inserts a link in the reply editor).
        document.addEventListener('keydown', function (e) {
            if (!(e.metaKey || e.ctrlKey) || e.altKey || e.shiftKey || (e.key !== 'k' && e.key !== 'K')) {
                return;
            }
            var active = document.activeElement;
            if (active && active !== body && (active.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(active.tagName))) {
                return;
            }
            if (input.offsetParent === null) {
                return; // hidden on small screens
            }
            e.preventDefault();
            input.focus();
            input.select();
        });
    });

    /* 3. Sidebar: "New Conversation" at the top, labelled Settings button -- */
    safe(function () {
        var buttons = document.querySelector('.sidebar-buttons');
        var folders = document.getElementById('folders');
        if (!buttons || !folders) {
            return;
        }

        var envelope = buttons.querySelector('a.btn > .glyphicon-envelope');
        if (envelope && !document.querySelector('.ct-new-conv')) {
            var original = envelope.parentNode;
            var newBtn = document.createElement('a');
            newBtn.className = 'btn btn-primary ct-new-conv';
            newBtn.href = original.getAttribute('href');
            newBtn.setAttribute('role', 'button');
            var icon = document.createElement('i');
            icon.className = 'glyphicon glyphicon-envelope';
            icon.setAttribute('aria-hidden', 'true');
            var label = document.createElement('span');
            label.textContent = tooltipTitle(original) || 'New Conversation';
            newBtn.appendChild(icon);
            newBtn.appendChild(label);
            folders.parentNode.insertBefore(newBtn, folders);
            original.classList.add('ct-moved');
        }

        var cog = buttons.querySelector('.dropdown-toggle > .glyphicon-cog');
        if (cog && !buttons.querySelector('.ct-btn-label')) {
            var group = cog.closest('.btn-group');
            var title = tooltipTitle(group) || tooltipTitle(cog.parentNode);
            if (title) {
                var span = document.createElement('span');
                span.className = 'ct-btn-label';
                span.textContent = title;
                cog.parentNode.insertBefore(span, cog.nextSibling);
            }
        }
    });

    /* 4. Light / Dark / Match my device ----------------------------------- */
    // The <head> script has already applied the saved choice; this adds the
    // menu and keeps "Match my device" in step with the device setting.
    var root = document.documentElement;
    var darkQuery = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
    var MODES = [
        { key: 'light', label: 'Light', icon: 'ct-i-sun' },
        { key: 'dark', label: 'Dark', icon: 'ct-i-moon' },
        { key: 'auto', label: 'Match my device', icon: 'ct-i-monitor' }
    ];
    var themeColour = document.querySelector('meta[name="theme-color"]');
    var lightThemeColour = themeColour ? themeColour.getAttribute('content') : null;

    function currentMode() {
        var m = root.getAttribute('data-ct-mode');
        return (m === 'dark' || m === 'auto') ? m : 'light';
    }

    function applyMode(mode) {
        var dark = mode === 'dark' || (mode === 'auto' && !!darkQuery && darkQuery.matches);
        root.setAttribute('data-ct-mode', mode);
        if (dark !== root.classList.contains('ct-dark')) {
            // Switch instantly rather than fading every colour separately
            root.classList.add('ct-switching');
            root.classList.toggle('ct-dark', dark);
            window.requestAnimationFrame(function () {
                window.requestAnimationFrame(function () {
                    root.classList.remove('ct-switching');
                });
            });
        }
        if (themeColour) {
            themeColour.setAttribute('content', dark ? '#16181d' : lightThemeColour);
        }
        var menuItems = document.querySelectorAll('.ct-mode-choice');
        Array.prototype.forEach.call(menuItems, function (a) {
            a.setAttribute('aria-checked', a.getAttribute('data-mode') === mode ? 'true' : 'false');
        });
        var icon = document.querySelector('.ct-mode-toggle .ct-mode-icon');
        if (icon) {
            var def = MODES.filter(function (x) { return x.key === mode; })[0];
            icon.className = 'ct-mode-icon ' + def.icon;
        }
    }

    function saveMode(mode) {
        var secure = window.location.protocol === 'https:' ? '; Secure' : '';
        document.cookie = 'clearviewtheme_mode=' + mode + '; path=/; max-age=31536000; SameSite=Lax' + secure;
    }

    safe(function () {
        var right = document.querySelector('.navbar-right');
        if (!right || right.querySelector('.ct-mode-item')) {
            return;
        }

        var item = document.createElement('li');
        item.className = 'dropdown ct-mode-item';

        var toggle = document.createElement('a');
        toggle.href = '#';
        toggle.className = 'dropdown-toggle dropdown-toggle-icon ct-mode-toggle';
        toggle.setAttribute('data-toggle', 'dropdown');
        toggle.setAttribute('role', 'button');
        toggle.setAttribute('aria-haspopup', 'true');
        toggle.setAttribute('aria-expanded', 'false');
        toggle.setAttribute('aria-label', 'Appearance');
        toggle.title = 'Appearance';
        var icon = document.createElement('i');
        icon.className = 'ct-mode-icon';
        icon.setAttribute('aria-hidden', 'true');
        var label = document.createElement('span');
        label.className = 'ct-mode-label';
        label.textContent = 'Appearance';
        toggle.appendChild(icon);
        toggle.appendChild(label);

        var menu = document.createElement('ul');
        menu.className = 'dropdown-menu dropdown-menu-right ct-mode-menu';
        menu.setAttribute('role', 'menu');
        MODES.forEach(function (m) {
            var li = document.createElement('li');
            li.setAttribute('role', 'none');
            var a = document.createElement('a');
            a.href = '#';
            a.className = 'ct-mode-choice';
            a.setAttribute('role', 'menuitemradio');
            a.setAttribute('data-mode', m.key);
            var i = document.createElement('i');
            i.className = m.icon;
            i.setAttribute('aria-hidden', 'true');
            var t = document.createElement('span');
            t.textContent = m.label;
            var tick = document.createElement('i');
            tick.className = 'ct-mode-tick';
            tick.setAttribute('aria-hidden', 'true');
            a.appendChild(i);
            a.appendChild(t);
            a.appendChild(tick);
            a.addEventListener('click', function (e) {
                e.preventDefault();
                saveMode(m.key);
                applyMode(m.key);
            });
            li.appendChild(a);
            menu.appendChild(li);
        });

        item.appendChild(toggle);
        item.appendChild(menu);

        // Just before the bell (or the account menu if there's no bell)
        var bell = right.querySelector(':scope > li.web-notifications');
        var before = bell || right.lastElementChild;
        right.insertBefore(item, before);
    });

    // Sync the menu ticks and the browser bar colour with the current mode
    // (also on pages without the menu, such as the login page).
    safe(function () {
        applyMode(currentMode());
    });

    if (darkQuery) {
        var onDeviceChange = function () {
            if (currentMode() === 'auto') {
                applyMode('auto');
            }
        };
        if (darkQuery.addEventListener) {
            darkQuery.addEventListener('change', onDeviceChange);
        } else if (darkQuery.addListener) {
            darkQuery.addListener(onDeviceChange);
        }
    }

    // Messages and drafts that carry their own colours are shown on a light
    // card in dark mode (see dark.css), so they look as the sender made them.
    var OWN_COLOURS = '[style*="color"], [style*="background"], [bgcolor], [background], font[color], style';

    function markPaper() {
        var bodies = document.querySelectorAll('.thread-content, .note-editable');
        Array.prototype.forEach.call(bodies, function (el) {
            var own = !!el.querySelector(OWN_COLOURS);
            if (own !== el.classList.contains('ct-paper')) {
                el.classList.toggle('ct-paper', own);
            }
        });
    }

    /* 5. Things that must be redone when FreeScout reloads the list ------- */

    var content = document.querySelector('.content-2col');

    // Page heading: folder name + "N conversations"
    function updateHeading() {
        if (!content || document.getElementById('conv-layout')) {
            return; // not a folder page
        }
        var folder = document.querySelector('#folders li.active .folder-name');
        if (!folder) {
            return;
        }
        var head = content.querySelector('.ct-page-head');
        if (!head) {
            head = document.createElement('div');
            head.className = 'ct-page-head';
            var h1 = document.createElement('h1');
            var count = document.createElement('span');
            count.className = 'ct-page-count';
            head.appendChild(h1);
            head.appendChild(count);
            var alerts = content.querySelector(':scope > .alerts');
            content.insertBefore(head, alerts ? alerts.nextSibling : content.firstChild);
        }
        var title = text(folder);
        if (text(head.querySelector('h1')) !== title) {
            head.querySelector('h1').textContent = title;
        }
        // First part of FreeScout's own (translated) totals line, e.g. "3 conversations"
        var totals = content.querySelector('.table-conversations .conv-totals');
        var summary = totals ? text(totals).split(/\s*[|·]\s*/)[0] : '';
        var countEl = head.querySelector('.ct-page-count');
        if (text(countEl) !== summary) {
            countEl.textContent = summary;
        }
    }

    // "3 conversations | 2 active | 1-3" -> "3 conversations · 2 active · 1-3"
    function tidyTotals() {
        var totals = document.querySelectorAll('.table-conversations .conv-totals');
        Array.prototype.forEach.call(totals, function (cell) {
            var walker = document.createTreeWalker(cell, NodeFilter.SHOW_TEXT, null);
            var node;
            while ((node = walker.nextNode())) {
                if (node.nodeValue.indexOf('|') !== -1) {
                    node.nodeValue = node.nodeValue.replace(/\s*\|\s*/g, ' · ');
                }
            }
        });
    }

    // Initials avatars in the customer column
    function initials(name) {
        // Words with at least one letter in any script ("Customer 12" -> "Customer")
        var hasLetter;
        try {
            hasLetter = new RegExp('\\p{L}', 'u');
        } catch (e) {
            hasLetter = /[^\d\s\W]/; // very old browsers: Latin letters only
        }
        var parts = name.split(/[\s._-]+/).filter(function (w) { return hasLetter.test(w); });
        if (!parts.length) {
            return '';
        }
        var first = Array.from(parts[0])[0] || '';
        var second = parts.length > 1 ? (Array.from(parts[parts.length - 1])[0] || '') : (Array.from(parts[0])[1] || '');
        return (first + second).toUpperCase();
    }

    function colourIndex(key) {
        var hash = 0;
        for (var i = 0; i < key.length; i++) {
            hash = ((hash << 5) - hash + key.charCodeAt(i)) | 0;
        }
        return Math.abs(hash) % 6;
    }

    function addAvatars() {
        var links = document.querySelectorAll('.table-conversations td.conv-customer > a');
        Array.prototype.forEach.call(links, function (link) {
            if (link.querySelector('.ct-avatar') || !link.querySelector('.conv-customer-line')) {
                return;
            }
            var name = text(link.querySelector('.conv-customer-name'));
            var email = text(link.querySelector('.conv-email')) || link.getAttribute('title') || '';
            // No name: use the part of the email before the @
            var letters = initials(name || email.split('@')[0]);
            if (!letters) {
                return;
            }
            // Wrap the existing name/email lines so they stack beside the avatar.
            var wrap = document.createElement('span');
            wrap.className = 'ct-customer-text';
            while (link.firstChild) {
                wrap.appendChild(link.firstChild);
            }
            var avatar = document.createElement('span');
            avatar.className = 'ct-avatar c' + colourIndex((email || name).toLowerCase());
            avatar.setAttribute('aria-hidden', 'true');
            avatar.textContent = letters;
            link.appendChild(avatar);
            link.appendChild(wrap);
        });
    }

    function refresh() {
        safe(addAvatars);
        safe(tidyTotals);
        safe(updateHeading);
        safe(markPaper);
    }

    refresh();

    // FreeScout swaps the list in place (paging, sorting, live updates).
    if (content && window.MutationObserver) {
        var queued = false;
        new MutationObserver(function () {
            if (queued) {
                return;
            }
            queued = true;
            window.requestAnimationFrame(function () {
                queued = false;
                refresh();
            });
        }).observe(content, { childList: true, subtree: true });
    }

    } // start()
})();
