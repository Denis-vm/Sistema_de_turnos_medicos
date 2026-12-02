(() => {
    'use strict';

    const agenda = document.querySelector('[data-agenda]');
    if (agenda) {
        const kpis = [...agenda.querySelectorAll('[data-filter-estado]')]

        kpis.forEach((k) => k.addEventListener('click', () =>{
            const activar = k.getAttribute('aria-pressed') !== 'true';

            kpis.forEach((o) => o.setAttribute('aria-pressed', 'false'));

         agenda.querySelectorAll('.pill.is-match').forEach((elemento) => {
            elemento.classList.remove('is-match');
            });            
        agenda.classList.toggle('is-filtering', activar)

            if(activar){
                k.setAttribute('aria-pressed', 'true');
                agenda.querySelectorAll(`.pill[data-estado="${k.dataset.filterEstado}"]`)
                .forEach((elemento) => elemento.classList.add('is-match'));            
            }
        }))

        const segs = [...agenda.querySelectorAll('[data-filter-turno]')];
        segs.forEach((s) => s.addEventListener('click', () => {
            segs.forEach((o) => o.classList.toggle('is-on', o === s));
            agenda.querySelectorAll('tbody tr[data-turno]').forEach((tr) => {
                tr.hidden = s.dataset.filterTurno !== 'todos' && tr.dataset.turno !== s.dataset.filterTurno;
            });
        }));
    }
})();