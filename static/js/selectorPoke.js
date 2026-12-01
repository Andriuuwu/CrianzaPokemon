(() => {
    const campo = document.getElementById("pokemon");
    const lista = document.getElementById("lista-pokemon");
    const elementos = [...lista.querySelectorAll("li[data-nombre]")];
    const sinResultados = lista.querySelector(".sin-resultados");

    const filtrar = () => {
        const consulta = campo.value.trim().toLowerCase();
        let hayCoincidencias = false;
        elementos.forEach(elemento => {
            const coincide = elemento.dataset.nombre.toLowerCase().includes(consulta);
            elemento.hidden = !coincide;
            if (coincide) hayCoincidencias = true;
        });
        sinResultados.hidden = hayCoincidencias;
    };

    const abrir = () => lista.classList.add("abierta");
    const cerrar = () => lista.classList.remove("abierta");

    campo.addEventListener("focus", () => { filtrar(); abrir(); });
    campo.addEventListener("input", () => { filtrar(); abrir(); });
    campo.addEventListener("blur", cerrar);
    campo.addEventListener("keydown", evento => { if (evento.key === "Escape") cerrar(); });

    // mousedown (no click) para que el campo no pierda el foco antes de elegir,
    // y para poder arrastrar la barra de scroll sin que se cierre la lista
    lista.addEventListener("mousedown", evento => {
        evento.preventDefault();
        const elemento = evento.target.closest("li[data-nombre]");
        if (!elemento) return;
        campo.value = elemento.dataset.nombre;
        cerrar();
        campo.dispatchEvent(new Event("change"));  // avisa a selectorMov.js y selectorHab.js
    });
})();
