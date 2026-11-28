(function () {
  var main = document.getElementById('pdMain');
  if (!main) { return; }

  var thumbs = document.querySelectorAll('.pd-thumb');

  function select(thumb) {
    main.src = thumb.getAttribute('data-full');
    Array.prototype.forEach.call(thumbs, function (t) { t.classList.remove('active'); });
    thumb.classList.add('active');
  }

  Array.prototype.forEach.call(thumbs, function (thumb) {
    thumb.addEventListener('mouseenter', function () { select(thumb); }); // hover, like Amazon
    thumb.addEventListener('click', function () { select(thumb); });      // tap on phones
    thumb.addEventListener('focus', function () { select(thumb); });      // keyboard
  });
})();
