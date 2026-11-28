(function () {
  var INTERVAL = 900; // milliseconds each picture stays on screen

  var cards = document.querySelectorAll('.portfolio-item .card');
  Array.prototype.forEach.call(cards, function (card) {
    var img = card.querySelector('.product-img[data-images]');
    if (!img) { return; }

    var urls = img.getAttribute('data-images').split('|');
    if (urls.length < 2) { return; }

    // Little dots showing how many pictures there are and which one is visible.
    var dotsBox = document.createElement('div');
    dotsBox.className = 'gallery-dots';
    var dots = urls.map(function (u, i) {
      var d = document.createElement('span');
      if (i === 0) { d.className = 'on'; }
      dotsBox.appendChild(d);
      return d;
    });
    img.parentNode.appendChild(dotsBox);

    var index = 0;
    var timer = null;
    var preloaded = false;

    function show(i) {
      dots[index].className = '';
      index = i;
      dots[index].className = 'on';
      img.src = urls[index];
    }

    function preload() {
      if (preloaded) { return; }
      preloaded = true;
      urls.forEach(function (u) { var im = new Image(); im.src = u; });
    }

    function start() {
      preload();
      if (timer) { return; }
      timer = setInterval(function () { show((index + 1) % urls.length); }, INTERVAL);
    }

    function stop() {
      if (timer) { clearInterval(timer); timer = null; }
      show(0); // go back to the main picture
    }

    card.addEventListener('mouseenter', start);
    card.addEventListener('mouseleave', stop);
    card.addEventListener('focusin', start);   // keyboard users
    card.addEventListener('focusout', stop);
  });
})();
