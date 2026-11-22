/*
  Panel behaviour ported from "Dimension" by HTML5 UP (CC BY 3.0) to plain JavaScript.
  Timings match the original: 325 ms phases, 25 ms activation tick.
*/
(function () {
  'use strict';

  var body = document.body;
  var header = document.getElementById('header');
  var footer = document.getElementById('footer');
  var main = document.getElementById('main');
  var articles = Array.prototype.slice.call(main.querySelectorAll(':scope > article'));
  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var delay = reduceMotion ? 10 : 325;
  var locked = false;
  var returnFocusTo = null;

  var show = function (el) { el.style.display = el === main ? 'flex' : ''; };
  var hide = function (el) { el.style.display = 'none'; };
  var byId = function (id) {
    for (var i = 0; i < articles.length; i++) if (articles[i].id === id) return articles[i];
    return null;
  };
  var activeArticle = function () {
    for (var i = 0; i < articles.length; i++) if (articles[i].classList.contains('active')) return articles[i];
    return null;
  };
  var focusArticle = function (article) {
    var heading = article.querySelector('h2');
    (heading || article).focus({ preventScroll: true });
  };
  var resetScroll = function () { window.scrollTo(0, 0); };
  // Autoplay muted, looping videos while their panel is open AND at least half the video is on screen.
  // They pause when scrolled away, when the tab is hidden or the panel closes. A visitor's own pause sticks.
  var autoVideos = Array.prototype.slice.call(document.querySelectorAll('video[data-autoplay]'));
  var onScreen = function (v) { return v._onScreen === true; };
  var autoPause = function (v) { if (!v.paused) { v._autoPausing = true; v.pause(); } };
  var syncVideo = function (v) {
    var article = v.closest('article');
    var shouldPlay = article && article.classList.contains('active') && onScreen(v) &&
                     document.visibilityState === 'visible' && !v._userPaused;
    if (shouldPlay && v.paused) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    else if (!shouldPlay) autoPause(v);
  };
  autoVideos.forEach(function (v) {
    v.addEventListener('pause', function () {
      if (v._autoPausing) { v._autoPausing = false; return; }
      if (!v.ended) v._userPaused = true;     // paused with the controls
    });
    v.addEventListener('play', function () { v._userPaused = false; });
  });
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { e.target._onScreen = e.intersectionRatio >= 0.5; syncVideo(e.target); });
    }, { threshold: [0, 0.5, 1] });
    autoVideos.forEach(function (v) { io.observe(v); });
  } else {
    autoVideos.forEach(function (v) { v._onScreen = true; });
  }
  document.addEventListener('visibilitychange', function () { autoVideos.forEach(syncVideo); });
  window.addEventListener('pagehide', function () { autoVideos.forEach(autoPause); });
  var playVideos = function (article) {
    Array.prototype.forEach.call(article.querySelectorAll('video[data-autoplay]'), function (v) {
      v._userPaused = false;           // reopening the panel starts it again
      syncVideo(v);
    });
  };
  var pauseVideos = function (article) {
    if (!article) return;
    Array.prototype.forEach.call(article.querySelectorAll('video'), autoPause);
  };

  // Initial animations: drop the preload state shortly after load.
  window.addEventListener('load', function () {
    window.setTimeout(function () { body.classList.remove('is-preload'); }, 100);
  });

  // Show a panel.
  function showArticle(id, initial) {
    var article = byId(id);
    if (!article) return;

    // Locked or first load: skip the delays.
    if (locked || initial === true) {
      body.classList.add('is-switching', 'is-article-visible');
      articles.forEach(function (a) { a.classList.remove('active'); hide(a); });
      hide(header); hide(footer);
      show(main); show(article);
      article.classList.add('active');
      focusArticle(article);
      playVideos(article);
      locked = false;
      window.setTimeout(function () { body.classList.remove('is-switching'); }, initial ? 1000 : 0);
      return;
    }

    locked = true;

    // A panel is already open: swap panels.
    if (body.classList.contains('is-article-visible')) {
      var current = activeArticle();
      if (current) { current.classList.remove('active'); pauseVideos(current); }
      window.setTimeout(function () {
        if (current) hide(current);
        show(article);
        window.setTimeout(function () {
          article.classList.add('active');
          resetScroll();
          focusArticle(article);
          playVideos(article);
          window.setTimeout(function () { locked = false; }, delay);
        }, 25);
      }, delay);
      return;
    }

    // Landing screen -> panel.
    returnFocusTo = document.activeElement;
    body.classList.add('is-article-visible');
    window.setTimeout(function () {
      hide(header); hide(footer);
      show(main); show(article);
      window.setTimeout(function () {
        article.classList.add('active');
        resetScroll();
        focusArticle(article);
        playVideos(article);
        window.setTimeout(function () { locked = false; }, delay);
      }, 25);
    }, delay);
  }

  // Close the open panel.
  function hideArticle(addState) {
    var article = activeArticle();
    if (!body.classList.contains('is-article-visible')) return;
    pauseVideos(article);

    if (addState === true) history.pushState(null, '', location.pathname + location.search);

    var restoreFocus = function () {
      var target = returnFocusTo;
      if (!target || !document.contains(target) || target === document.body) {
        target = article ? header.querySelector('nav a[href="#' + article.id + '"]') : null;
      }
      if (target) target.focus({ preventScroll: true });
      returnFocusTo = null;
    };

    if (locked) {
      body.classList.add('is-switching');
      if (article) { article.classList.remove('active'); hide(article); }
      hide(main);
      show(footer); show(header);
      body.classList.remove('is-article-visible');
      locked = false;
      body.classList.remove('is-switching');
      resetScroll();
      restoreFocus();
      return;
    }

    locked = true;
    if (article) article.classList.remove('active');
    window.setTimeout(function () {
      if (article) hide(article);
      hide(main);
      show(footer); show(header);
      window.setTimeout(function () {
        body.classList.remove('is-article-visible');
        resetScroll();
        restoreFocus();
        window.setTimeout(function () { locked = false; }, delay);
      }, 25);
    }, delay);
  }

  // Close buttons, and keep clicks inside a panel from closing it.
  articles.forEach(function (article) {
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'close';
    btn.innerHTML = '<span class="sr-only">Close</span>';
    btn.addEventListener('click', function () { location.hash = ''; });
    article.appendChild(btn);
    article.addEventListener('click', function (e) { e.stopPropagation(); });
    var heading = article.querySelector('h2');
    if (heading) heading.setAttribute('tabindex', '-1');
  });

  // Click on the background closes the panel.
  body.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('.popup-overlay, .lightbox')) return;
    if (body.classList.contains('is-article-visible')) hideArticle(true);
  });

  // Escape closes the dialog first, then the panel.
  // keydown runs before the dialog's own handler, so an open dialog is still visible here.
  document.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    if (document.querySelector('.popup-overlay.is-visible, .lightbox.is-visible')) return;
    if (body.classList.contains('is-article-visible')) hideArticle(true);
  });

  window.addEventListener('hashchange', function (e) {
    if (location.hash === '' || location.hash === '#') {
      e.preventDefault();
      hideArticle();
    } else if (byId(location.hash.substr(1))) {
      e.preventDefault();
      showArticle(location.hash.substr(1));
    }
  });

  if ('scrollRestoration' in history) history.scrollRestoration = 'manual';

  // Initialise.
  articles.forEach(hide);
  main.style.display = 'none';
  if (location.hash !== '' && location.hash !== '#' && byId(location.hash.substr(1))) {
    window.addEventListener('load', function () { showArticle(location.hash.substr(1), true); });
  }


  /* ---------- Image viewer ---------- */
  var lb = document.getElementById('lightbox');
  if (lb) {
    var lbImg = lb.querySelector('img');
    var lbCap = lb.querySelector('.lb-caption');
    var lbCount = lb.querySelector('.lb-count');
    var lbClose = lb.querySelector('.lb-close');
    var lbPrev = lb.querySelector('.lb-prev');
    var lbNext = lb.querySelector('.lb-next');
    var items = [], index = 0, opener = null;

    var render = function () {
      var a = items[index];
      var thumb = a.querySelector('img');
      lbImg.src = a.getAttribute('href');
      lbImg.alt = thumb ? thumb.alt : '';
      lbCap.textContent = a.getAttribute('data-caption') || (thumb ? thumb.alt : '');
      lbCount.textContent = items.length > 1 ? (index + 1) + ' / ' + items.length : '';
      lb.classList.toggle('is-single', items.length < 2);
      // Warm the next image.
      if (items.length > 1) { var n = new Image(); n.src = items[(index + 1) % items.length].getAttribute('href'); }
    };
    var openLb = function (a) {
      var group = a.getAttribute('data-gallery');
      items = group ? Array.prototype.slice.call(document.querySelectorAll('a.zoom[data-gallery="' + group + '"]')) : [a];
      index = Math.max(0, items.indexOf(a));
      opener = a;
      render();
      lb.classList.add('is-visible');
      lb.setAttribute('aria-hidden', 'false');
      lbClose.focus();
    };
    var closeLb = function () {
      lb.classList.remove('is-visible');
      lb.setAttribute('aria-hidden', 'true');
      if (opener) opener.focus({ preventScroll: true });
    };
    var step = function (d) { index = (index + d + items.length) % items.length; render(); };

    document.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a.zoom');
      if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      openLb(a);
    }, true); // capture: panels stop click propagation
    lbClose.addEventListener('click', closeLb);
    lbPrev.addEventListener('click', function () { step(-1); });
    lbNext.addEventListener('click', function () { step(1); });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target.tagName === 'FIGURE') closeLb(); });
    document.addEventListener('keydown', function (e) {
      if (!lb.classList.contains('is-visible')) return;
      if (e.key === 'Escape') { e.preventDefault(); closeLb(); }
      else if (e.key === 'ArrowLeft' && items.length > 1) step(-1);
      else if (e.key === 'ArrowRight' && items.length > 1) step(1);
      else if (e.key === 'Tab') {
        var f = [lbClose, lbPrev, lbNext].filter(function (b) { return b.offsetParent !== null; });
        var i = f.indexOf(document.activeElement);
        e.preventDefault();
        f[(i + (e.shiftKey ? -1 : 1) + f.length) % f.length].focus();
      }
    });
    // Swipe on touch screens.
    var x0 = null;
    lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) {
      if (x0 === null || items.length < 2) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) step(dx < 0 ? 1 : -1);
    });
  }

  /* ---------- Contact form ---------- */
  var form = document.getElementById('contact-form');
  var popup = document.getElementById('successPopup');
  var popupBtn = document.getElementById('popupCloseBtn');
  var status = document.getElementById('form-status');
  if (!form || !popup || !popupBtn) return;

  var lastFocus = null;
  var openPopup = function () {
    lastFocus = document.activeElement;
    popup.classList.add('is-visible');
    popup.setAttribute('aria-hidden', 'false');
    popupBtn.focus();
  };
  var closePopup = function () {
    popup.classList.remove('is-visible');
    popup.setAttribute('aria-hidden', 'true');
    if (lastFocus) lastFocus.focus({ preventScroll: true });
  };
  popupBtn.addEventListener('click', closePopup);
  popup.addEventListener('click', function (e) { if (e.target === popup) closePopup(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && popup.classList.contains('is-visible')) { e.preventDefault(); closePopup(); }
    if (e.key === 'Tab' && popup.classList.contains('is-visible')) { e.preventDefault(); popupBtn.focus(); }
  });

  // Field validation with readable messages.
  var messages = {
    name: 'Enter your name.',
    email: 'Enter an email address like name@example.com.',
    message: 'Write a message before sending.'
  };
  var validate = function () {
    var firstBad = null;
    Array.prototype.forEach.call(form.querySelectorAll('input[required], textarea[required]'), function (el) {
      var err = document.getElementById(el.id + '-error');
      var ok = el.value.trim() !== '' && el.checkValidity();
      el.classList.toggle('is-invalid', !ok);
      el.setAttribute('aria-invalid', ok ? 'false' : 'true');
      if (err) err.textContent = ok ? '' : messages[el.name];
      if (!ok && !firstBad) firstBad = el;
    });
    if (firstBad) firstBad.focus();
    return !firstBad;
  };
  form.addEventListener('reset', function () {
    Array.prototype.forEach.call(form.querySelectorAll('.is-invalid'), function (el) {
      el.classList.remove('is-invalid'); el.removeAttribute('aria-invalid');
    });
    Array.prototype.forEach.call(form.querySelectorAll('.field-error'), function (el) { el.textContent = ''; });
    status.textContent = '';
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    status.textContent = '';
    if (!validate()) return;

    var endpoint = form.getAttribute('data-endpoint');
    var data = new FormData(form);

    // No form service configured yet: hand the message to the visitor's email app.
    if (!endpoint) {
      var to = form.getAttribute('data-mailto');
      var subject = 'Message from ' + data.get('name') + ' via bipul-roy-ai.github.io';
      var bodyText = data.get('message') + '\n\n— ' + data.get('name') + ' (' + data.get('email') + ')';
      window.location.href = 'mailto:' + to + '?subject=' + encodeURIComponent(subject) +
        '&body=' + encodeURIComponent(bodyText);
      status.textContent = 'Your email app should open with this message filled in. If it doesn’t, write to ' + to + '.';
      return;
    }

    var submit = form.querySelector('input[type="submit"]');
    submit.disabled = true;
    submit.value = 'Sending…';
    fetch(endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
      .then(function (res) {
        if (res.ok) { form.reset(); openPopup(); }
        else { status.textContent = 'The message wasn’t sent: the form service returned an error (' + res.status + '). Try again, or email ' + form.getAttribute('data-mailto') + '.'; }
      })
      .catch(function () {
        status.textContent = 'The message wasn’t sent: check your internet connection and try again, or email ' + form.getAttribute('data-mailto') + '.';
      })
      .then(function () { submit.disabled = false; submit.value = 'Send message'; });
  });
})();
