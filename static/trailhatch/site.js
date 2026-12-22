document.addEventListener("click", async (event) => {
    const button = event.target.closest("button");
    if (!button) return;
    if (button.dataset.confirm && !window.confirm(button.dataset.confirm)) {
        event.preventDefault();
        return;
    }
    if (button.dataset.copy) {
        const input = document.getElementById(button.dataset.copy);
        try {
            await navigator.clipboard.writeText(input.value);
            button.textContent = "Copied";
        } catch {
            input.focus();
            input.select();
            button.textContent = "Select and copy";
        }
    }
});
function drawRoute(canvas) {
    const rows = canvas.closest(".day").querySelectorAll(".activity");
    const points = Array.from(rows, row => [Number(row.dataset.lng), Number(row.dataset.lat)]);
    if (!points.length) return;
    const context = canvas.getContext("2d");
    const width = canvas.width = Math.max(280, canvas.clientWidth * devicePixelRatio);
    const height = canvas.height = 140 * devicePixelRatio;
    const xs = points.map(p => p[0]);
    const ys = points.map(p => p[1]);
    const scaleX = Math.max(...xs) - Math.min(...xs) || 1;
    const scaleY = Math.max(...ys) - Math.min(...ys) || 1;
    const margin = 24 * devicePixelRatio;
    const projected = points.map(([x, y]) => [xs.length === 1 ? width / 2 : margin + (x - Math.min(...xs)) / scaleX * (width - 2 * margin),
        ys.length === 1 ? height / 2 : margin + (Math.max(...ys) - y) / scaleY * (height - 2 * margin)]);
    context.strokeStyle = "#a5b29d";
    context.lineWidth = devicePixelRatio;
    for (let i = 1; i < 5; i++) {
        context.beginPath();
        context.moveTo(width * i / 5, 0);
        context.lineTo(width * i / 5, height);
        context.stroke();
    }
    context.strokeStyle = "#254d3a";
    context.lineWidth = 2.5 * devicePixelRatio;
    context.setLineDash([5 * devicePixelRatio, 4 * devicePixelRatio]);
    context.beginPath();
    projected.forEach(([x,y], i) => i === 0 ? context.moveTo(x,y) : context.lineTo(x,y));
    context.stroke();
    context.setLineDash([]);
    projected.forEach(([x, y], i) => {
        context.fillStyle = "#254d3a";
        context.beginPath();
        context.arc(x, y, 12 * devicePixelRatio, 0, Math.PI * 2);
        context.fill();
        context.fillStyle = "#ffffff";
        context.textAlign = "center";
        context.textBaseline = "middle";
        context.font = "bold " + 11 * devicePixelRatio + "px sans-serif";
        context.fillText(String(i + 1), x, y);
    });
}
document.querySelectorAll(".route-map").forEach(canvas => {
    drawRoute(canvas);
    if (window.ResizeObserver) new ResizeObserver(() => drawRoute(canvas)).observe(canvas);
});

// Keep the native select as the form's source of truth and enhance its presentation.
let dropdownIndex = 0;
function enhanceSelect(select) {
    if (select.multiple || select.size > 1 || select.disabled || select.closest('.select-shell')) return;
    const id = 'trailhatch-select-' + (++dropdownIndex);
    const shell = document.createElement('div');
    shell.className = 'select-shell';
    select.before(shell);
    shell.append(select);
    const trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.id = id;
    trigger.className = 'select-trigger';
    trigger.setAttribute('role', 'combobox');
    trigger.setAttribute('aria-haspopup', 'listbox');
    trigger.setAttribute('aria-expanded', 'false');
    trigger.setAttribute('aria-controls', id + '-options');
    if (select.required) trigger.setAttribute('aria-required', 'true');
    if (select.getAttribute('aria-describedby')) trigger.setAttribute('aria-describedby', select.getAttribute('aria-describedby'));
    const label = select.labels?.[0];
    const valueLabel = document.createElement('span');
    valueLabel.id = id + '-value';
    const chevron = document.createElement('span');
    chevron.className = 'select-chevron';
    chevron.setAttribute('aria-hidden', 'true');
    trigger.append(valueLabel, chevron);
    if (label) {
        if (!label.id) label.id = id + '-label';
        if (label.htmlFor) label.htmlFor = id;
        trigger.setAttribute('aria-labelledby', label.id + ' ' + valueLabel.id);
    }
    const panel = document.createElement('div');
    panel.className = 'select-dropdown';
    panel.hidden = true;
    const list = document.createElement('div');
    list.className = 'select-options';
    list.id = id + '-options';
    list.setAttribute('role', 'listbox');
    if (label) list.setAttribute('aria-labelledby', label.id);
    const options = Array.from(select.options).map((option, index) => {
        const item = document.createElement('button');
        item.type = 'button';
        item.tabIndex = -1;
        item.className = 'select-option';
        item.setAttribute('role', 'option');
        item.setAttribute('aria-selected', 'false');
        item.textContent = option.textContent;
        if (option.disabled) {
            item.disabled = true;
            item.setAttribute('aria-disabled', 'true');
        }
        item.addEventListener('click', () => choose(index));
        list.append(item);
        return item;
    });
    const search = options.length > 10 ? document.createElement('input') : null;
    if (search) shell.classList.add('long-select');
    const empty = document.createElement('p');
    empty.textContent = 'No matching options';
    empty.className = 'select-empty';
    empty.hidden = true;
    if (search) {
        search.className = 'select-search';
        search.type = 'search';
        search.placeholder = 'Search options…';
        search.setAttribute('aria-label', 'Search dropdown options');
        panel.append(search);
    }
    panel.append(list, empty);
    shell.append(trigger, panel);
    select.classList.add('select-native');
    select.tabIndex = -1;
    select.setAttribute('aria-hidden', 'true');

    function sync() {
        valueLabel.textContent = select.options[select.selectedIndex]?.textContent || 'Choose an option';
        options.forEach((item, index) => item.setAttribute('aria-selected', String(index === select.selectedIndex)));
        trigger.removeAttribute('aria-invalid');
    }
    function visible() { return options.filter(item => !item.hidden && !item.disabled); }
    function filter() {
        const query = search?.value.trim().toLowerCase() || '';
        options.forEach(item => { item.hidden = !item.textContent.toLowerCase().includes(query); });
        empty.hidden = visible().length !== 0;
    }
    function close(focus = false) {
        if (panel.hidden) return;
        panel.hidden = true;
        shell.classList.remove('is-open', 'open-up');
        trigger.setAttribute('aria-expanded', 'false');
        if (focus) trigger.focus();
    }
    function open(focus = true) {
        document.querySelectorAll('.select-shell.is-open').forEach(other => {
            if (other !== shell) other.dispatchEvent(new Event('close-dropdown'));
        });
        if (search) {
            search.value = '';
            filter();
        }
        const rect = trigger.getBoundingClientRect();
        shell.classList.toggle('open-up', window.innerHeight - rect.bottom < 310 && rect.top > 310);
        panel.hidden = false;
        shell.classList.add('is-open');
        trigger.setAttribute('aria-expanded', 'true');
        if (focus) (search || options[select.selectedIndex] || visible()[0])?.focus();
    }
    function choose(index) {
        if (select.options[index].disabled) return;
        select.selectedIndex = index;
        sync();
        select.dispatchEvent(new Event('input', {bubbles: true}));
        select.dispatchEvent(new Event('change', {bubbles: true}));
        close(true);
    }
    function move(direction) {
        const candidates = visible();
        if (!candidates.length) return;
        const current = candidates.indexOf(document.activeElement);
        const index = current < 0 ? (direction > 0 ? 0 : candidates.length - 1) : (current + direction + candidates.length) % candidates.length;
        candidates[index].focus();
    }
    trigger.addEventListener('click', () => panel.hidden ? open() : close(true));
    trigger.addEventListener('keydown', event => {
        if (['ArrowDown', 'ArrowUp'].includes(event.key)) {
            event.preventDefault();
            open(false);
            move(event.key === 'ArrowDown' ? 1 : -1);
        } else if (event.key === 'Escape') close(true);
        else if (event.key.length === 1 && /[a-z0-9]/i.test(event.key)) {
            const index = options.findIndex(item => !item.disabled && item.textContent.toLowerCase().startsWith(event.key.toLowerCase()));
            if (index >= 0) { event.preventDefault(); choose(index); }
        }
    });
    panel.addEventListener('keydown', event => {
        if (event.key === 'Escape') { event.preventDefault(); close(true); }
        else if (event.key === 'ArrowDown' || event.key === 'ArrowUp') { event.preventDefault(); move(event.key === 'ArrowDown' ? 1 : -1); }
        else if ((event.key === 'Home' || event.key === 'End') && event.target !== search) {
            event.preventDefault();
            const candidates = visible();
            (event.key === 'Home' ? candidates[0] : candidates.at(-1))?.focus();
        } else if (event.key === 'Enter' && event.target === search) {
            event.preventDefault();
            const first = visible()[0];
            if (first) choose(options.indexOf(first));
        }
    });
    search?.addEventListener('input', filter);
    shell.addEventListener('close-dropdown', () => close());
    document.addEventListener('pointerdown', event => { if (!shell.contains(event.target)) close(); });
    document.addEventListener('focusin', event => { if (!shell.contains(event.target)) close(); });
    select.addEventListener('change', sync);
    select.addEventListener('invalid', event => { event.preventDefault(); trigger.setAttribute('aria-invalid', 'true'); trigger.focus(); open(); });
    select.form?.addEventListener('reset', () => setTimeout(sync));
    sync();
}
document.querySelectorAll('select').forEach(enhanceSelect);

// Password visibility, strength feedback and password matching.
document.querySelectorAll('input[type="password"]').forEach(input => {
    if (!input.closest('.password-input')) {
        const wrap = document.createElement('div');
        wrap.className = 'password-input';
        input.before(wrap);
        wrap.append(input);
        const toggle = document.createElement('button');
        toggle.type = 'button';
        toggle.className = 'eye-toggle';
        toggle.setAttribute('aria-label', 'Show password');
        toggle.setAttribute('aria-pressed', 'false');
        const eye = document.createElement('span');
        eye.className = 'eye-icon';
        eye.setAttribute('aria-hidden', 'true');
        const text = document.createElement('span');
        text.textContent = 'Show';
        toggle.append(eye, text);
        wrap.append(toggle);
    }
    const toggle = input.closest('.password-input').querySelector('.eye-toggle');
    toggle.addEventListener('click', () => {
        const show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        toggle.setAttribute('aria-pressed', String(show));
        toggle.setAttribute('aria-label', show ? 'Hide password' : 'Show password');
        toggle.lastElementChild.textContent = show ? 'Hide' : 'Show';
    });
});
const strength = document.querySelector('.password-strength');
const password = document.querySelector('[name="password1"], [name="new_password1"]');
const confirmation = document.querySelector('[name="password2"], [name="new_password2"]');
const match = document.querySelector('.password-match');
if (strength && password) {
    const labels = ['Use at least 10 characters.', 'Weak · add length and variety.', 'Fair · use a longer phrase.', 'Good · add more variety.', 'Strong password estimate'];
    const update = () => {
        const value = password.value;
        const types = [/[a-z]/.test(value), /[A-Z]/.test(value), /\d/.test(value), /[^a-zA-Z0-9]/.test(value)].filter(Boolean).length;
        let score = value.length < 10 ? (value ? 1 : 0) : value.length < 12 ? 2 : types >= 3 ? 4 : 3;
        if (/^(.)\1+$/.test(value) || /password|123456|qwerty/i.test(value)) score = Math.min(score, 1);
        strength.querySelector('.strength-track').dataset.score = String(score);
        strength.querySelector('.strength-label').textContent = labels[score];
        if (confirmation && match) {
            const matches = confirmation.value === password.value;
            match.textContent = confirmation.value ? (matches ? 'Passwords match' : 'Passwords do not match') : '';
            match.dataset.state = matches ? 'success' : 'error';
        }
    };
    password.addEventListener('input', update);
    confirmation?.addEventListener('input', update);
    update();
}

// A debounced availability query; stale responses cannot overwrite newer input.
const username = document.querySelector('[data-username-check]');
const feedback = document.querySelector('.username-feedback');
if (username && feedback) {
    let timer, controller, revision = 0;
    const endpoint = username.closest('form').dataset.usernameUrl;
    username.addEventListener('input', () => {
        clearTimeout(timer);
        controller?.abort();
        const current = ++revision;
        const value = username.value.trim().toLowerCase();
        feedback.dataset.state = '';
        if (!/^[a-z0-9][a-z0-9._-]{2,31}$/.test(value)) {
            feedback.textContent = value ? 'Use 3–32 letters, numbers, dots, hyphens or underscores.' : 'Choose a unique username.';
            return;
        }
        feedback.textContent = 'Checking availability…';
        timer = setTimeout(async () => {
            controller = new AbortController();
            try {
                const response = await fetch(endpoint + '?' + new URLSearchParams({username: value}), {signal: controller.signal, cache: 'no-store'});
                if (!response.ok) throw new Error('Availability check failed');
                const data = await response.json();
                if (current !== revision) return;
                feedback.dataset.state = data.available ? 'success' : 'error';
                feedback.textContent = data.available ? 'Username is available.' : 'That username is already taken.';
            } catch (error) {
                if (error.name !== 'AbortError' && current === revision) feedback.textContent = 'Unable to check right now. We will verify when you submit.';
            }
        }, 350);
    });
}

// Google v2 uses an explicit, responsive widget inside each protected form.
window.trailhatchCaptchaReady = () => {
    document.querySelectorAll('[data-captcha-mode="v2"]').forEach(panel => {
        const status = panel.querySelector('.captcha-status');
        const widget = window.grecaptcha.render(panel.querySelector('.captcha-widget'), {
            sitekey: panel.dataset.siteKey,
            size: panel.clientWidth < 320 ? 'compact' : 'normal',
            theme: 'light',
            callback: () => { status.textContent = ''; },
            'expired-callback': () => { status.textContent = 'Security check expired. Please complete it again.'; },
            'error-callback': () => { status.textContent = 'Security check unavailable. Please retry.'; },
        });
        panel.closest('form').addEventListener('submit', event => {
            if (!window.grecaptcha.getResponse(widget)) {
                event.preventDefault();
                status.textContent = 'Complete the security check before continuing.';
            }
        });
    });
};

// v3 tokens are created only when the user submits and are sent immediately.
document.querySelectorAll('[data-captcha-mode="v3"]').forEach(panel => {
    const form = panel.closest('form');
    const status = panel.querySelector('.captcha-status');
    const token = panel.querySelector('[name="g-recaptcha-response"]');
    let pending = false;
    let ready = false;
    let attempt = 0;
    form.addEventListener('submit', event => {
        if (ready) { ready = false; return; }
        event.preventDefault();
        if (pending) return;
        if (!window.grecaptcha || typeof window.grecaptcha.ready !== 'function' || typeof window.grecaptcha.execute !== 'function') {
            status.textContent = 'Security check unavailable. Please retry.';
            return;
        }
        pending = true;
        const current = ++attempt;
        status.textContent = 'Checking security…';
        const submitter = event.submitter;
        const timeout = setTimeout(() => {
            if (current !== attempt) return;
            attempt++;
            pending = false;
            status.textContent = 'The security check timed out. Please try again.';
        }, 10000);
        window.grecaptcha.ready(() => {
            if (current !== attempt) return;
            Promise.resolve().then(() => window.grecaptcha.execute(panel.dataset.siteKey, {action: panel.dataset.captchaAction})).then(value => {
                if (current !== attempt) return;
                clearTimeout(timeout);
                token.value = value;
                pending = false;
                status.textContent = '';
                if (!submitter?.formNoValidate && !form.checkValidity()) { token.value = ''; return; }
                ready = true;
                if (submitter) form.requestSubmit(submitter);
                else form.requestSubmit();
            }).catch(() => {
                if (current !== attempt) return;
                clearTimeout(timeout);
                pending = false;
                status.textContent = 'Security check unavailable. Please try again.';
            });
        });
    });
});

// The story rail can be explored with scrolling, keyboard or its navigation controls.
const story = document.querySelector('[data-story-track]');
if (story) {
    const previous = document.querySelector('[data-story-prev]');
    const next = document.querySelector('[data-story-next]');
    const update = () => {
        previous.disabled = story.scrollLeft <= 2;
        next.disabled = story.scrollLeft + story.clientWidth >= story.scrollWidth - 3;
    };
    const scroll = direction => story.scrollBy({left: direction * (story.querySelector('.story-card').clientWidth + 20), behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth'});
    previous.addEventListener('click', () => scroll(-1));
    next.addEventListener('click', () => scroll(1));
    story.addEventListener('scroll', update, {passive: true});
    window.addEventListener('resize', update);
    update();
}
const scene = document.querySelector('[data-rail-scene]');
if (scene) {
    const button = scene.querySelector('[data-motion-toggle]');
    button.addEventListener('click', () => {
        const paused = scene.dataset.paused !== 'true';
        scene.dataset.paused = String(paused);
        button.setAttribute('aria-pressed', String(paused));
        button.textContent = paused ? 'Play motion' : 'Pause motion';
    });
    if ('IntersectionObserver' in window) {
        const observer = new IntersectionObserver(entries => {
            scene.dataset.offscreen = String(!entries[0].isIntersecting);
        });
        observer.observe(scene);
    }
}
