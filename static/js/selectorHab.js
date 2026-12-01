(() => {
    const campoPokemon = document.getElementById("pokemon");
    const listaPokemon = document.getElementById("lista-pokemon");
    const campoHabilidad = document.getElementById("campo-habilidad");
    const listaHabilidades = document.getElementById("lista-habilidades");

    let pokemonActual = null;   // id del Pokémon elegido (o null)
    let disponibles = [];       // textos: "Blaze", "Solar Power (Oculta)"...

    const abrir = () => listaHabilidades.classList.add("abierta");
    const cerrar = () => listaHabilidades.classList.remove("abierta");

    // Mismo criterio que selectorMov.js: el nombre debe coincidir exacto
    const buscarIdPokemon = () => {
        const valor = campoPokemon.value.trim().toLowerCase();
        const elemento = [...listaPokemon.querySelectorAll("li[data-nombre]")]
            .find(fila => fila.dataset.nombre.toLowerCase() === valor);
        return elemento ? elemento.dataset.id : null;
    };

    const pintarLista = () => {
        const consulta = campoHabilidad.value.trim().toLowerCase();
        listaHabilidades.innerHTML = "";
        const opciones = disponibles.filter(habilidad => habilidad.toLowerCase().includes(consulta));
        if (opciones.length === 0) {
            const elemento = document.createElement("li");
            elemento.className = "sin-resultados";
            elemento.textContent = "Sin resultados";
            listaHabilidades.appendChild(elemento);
            return;
        }
        opciones.forEach(habilidad => {
            const elemento = document.createElement("li");
            elemento.dataset.nombre = habilidad;
            elemento.textContent = habilidad;
            listaHabilidades.appendChild(elemento);
        });
    };

    const actualizar = () => {
        campoHabilidad.disabled = !pokemonActual;
        campoHabilidad.placeholder = pokemonActual ? "Escribe para buscar..."
                                                   : "Primero elige un Pokémon";
        pintarLista();
    };

    const cambioPokemon = async () => {
        const id = buscarIdPokemon();
        if (id === pokemonActual) return;

        pokemonActual = id;
        disponibles = [];
        campoHabilidad.value = "";
        actualizar();
        if (!id) return;

        try {
            const respuesta = await fetch(`/api/habilidades/${id}`);
            if (!respuesta.ok) throw new Error();
            const datos = await respuesta.json();   // [{nombre, oculta}, ...]
            if (pokemonActual === id) {             // por si cambió de Pokémon mientras cargaba
                disponibles = datos.map(habilidad =>
                    habilidad.oculta ? `${habilidad.nombre} (Oculta)` : habilidad.nombre);
                actualizar();
            }
        } catch {
            campoHabilidad.placeholder = "No se pudieron cargar las habilidades";
        }
    };

    // Si lo escrito no es una habilidad de la lista, se borra al salir del campo
    const validar = () => {
        const valor = campoHabilidad.value.trim().toLowerCase();
        const exacta = disponibles.find(habilidad => habilidad.toLowerCase() === valor);
        campoHabilidad.value = exacta || "";
    };

    // Eventos
    campoPokemon.addEventListener("input", cambioPokemon);
    campoPokemon.addEventListener("change", cambioPokemon);

    campoHabilidad.addEventListener("focus", () => { pintarLista(); abrir(); });
    campoHabilidad.addEventListener("input", () => { pintarLista(); abrir(); });
    campoHabilidad.addEventListener("blur", () => { cerrar(); validar(); });
    campoHabilidad.addEventListener("keydown", evento => { if (evento.key === "Escape") cerrar(); });

    // mousedown (no click) para que el campo no pierda el foco antes de elegir
    listaHabilidades.addEventListener("mousedown", evento => {
        evento.preventDefault();
        const elemento = evento.target.closest("li[data-nombre]");
        if (!elemento) return;
        campoHabilidad.value = elemento.dataset.nombre;
        cerrar();
    });

    actualizar();
    cambioPokemon();   // por si el navegador restauró el texto al recargar
})();
