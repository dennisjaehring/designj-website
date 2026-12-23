/* Filter-Knoepfe auf der Ratgeber-Uebersicht.
   Ausgelagert aus ratgeber.html (21.12.2026): mit der Content-Security-Policy
   in _headers fuehrt der Browser kein Skript mehr aus, das direkt in der Seite
   steht. Statt 'unsafe-inline' zu erlauben, liegt der Code jetzt als Datei vor. */
(function(){
  var pills = document.querySelectorAll('.rg-filter button');
  var cards = document.querySelectorAll('.rg-card');
  pills.forEach(function(b){
    b.addEventListener('click', function(){
      var f = b.getAttribute('data-filter');
      pills.forEach(function(p){ p.classList.toggle('is-active', p === b); });
      cards.forEach(function(c){
        c.style.display = (f === 'all' || c.getAttribute('data-cat') === f) ? '' : 'none';
      });
    });
  });
})();
