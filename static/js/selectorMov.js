(() => {
    const MAXIMO = 4;

    const campoPokemon = document.getElementById("pokemon");
    const listaPokemon = document.getElementById("lista-pokemon");
    const casillaMovimiento = document.getElementById("casilla-movimiento");
    const campoMovimiento = document.getElementById("campo-movimiento");
    const listaMovimientos = document.getElementById("lista-movimientos");
    const contenedorFichas = document.getElementById("fichas-movimientos");

    let pokemonActual = null;   // id del Pokémon elegido (o null)
    let disponibles = [];       // movimientos que ese Pokémon puede aprender
    let elegidos = [];          // movimientos seleccionados (máx. 4)

    const abrir = () => listaMovimientos.classList.add("abierta");
    const cerrar = () => listaMovimientos.classList.remove("abierta");

    // Busca el id del Pokémon cuyo nombre coincide exactamente con lo escrito
    const buscarIdPokemon = () => {
        const valor = campoPokemon.value.trim().toLowerCase();
        const elemento = [...listaPokemon.querySelectorAll("li[data-nombre]")]
            .find(fila => fila.dataset.nombre.toLowerCase() === valor);
        return elemento ? elemento.dataset.id : null;
    };

    const pintarFichas = () => {
        contenedorFichas.innerHTML = "";
        elegidos.forEach(movimiento => {
            const ficha = document.createElement("span");
            ficha.className = "ficha";
            ficha.textContent = movimiento;

            const botonQuitar = document.createElement("span");
            botonQuitar.className = "ficha-quitar";
            botonQuitar.textContent = "×";
            botonQuitar.addEventListener("click", () => {
                elegidos = elegidos.filter(elegido => elegido !== movimiento);
                actualizar();
            });

            ficha.appendChild(botonQuitar);
            contenedorFichas.appendChild(ficha);
        });
    };

    const pintarLista = () => {
        const consulta = campoMovimiento.value.trim().toLowerCase();
        listaMovimientos.innerHTML = "";
        const opciones = disponibles.filter(
            movimiento => !elegidos.includes(movimiento) && movimiento.toLowerCase().includes(consulta)
        );
        if (opciones.length === 0) {
            const elemento = document.createElement("li");
            elemento.className = "sin-resultados";
            elemento.textContent = "Sin resultados";
            listaMovimientos.appendChild(elemento);
            return;
        }
        opciones.forEach(movimiento => {
            const elemento = document.createElement("li");
            elemento.dataset.nombre = movimiento;
            elemento.textContent = movimiento;
            listaMovimientos.appendChild(elemento);
        });
    };

    const actualizar = () => {
        const lleno = elegidos.length >= MAXIMO;
        campoMovimiento.disabled = !pokemonActual || lleno;
        campoMovimiento.placeholder = !pokemonActual ? "Primero elige un Pokémon"
            : lleno ? "Máximo 4 movimientos"
            : "Escribe para buscar...";
        if (lleno) cerrar();
        pintarFichas();
        pintarLista();
    };

    const cambioPokemon = async () => {
        const id = buscarIdPokemon();
        if (id === pokemonActual) return;

        pokemonActual = id;
        elegidos = [];
        disponibles = [];
        campoMovimiento.value = "";
        actualizar();
        if (!id) return;

        try {
            const respuesta = await fetch(`/api/movimientos/${id}`);
            if (!respuesta.ok) throw new Error();
            const datos = await respuesta.json();
            if (pokemonActual === id) {      // por si cambió de Pokémon mientras cargaba
                disponibles = datos;
                actualizar();
            }
        } catch {
            campoMovimiento.placeholder = "No se pudieron cargar los movimientos";
        }
    };

    // Eventos
    campoPokemon.addEventListener("input", cambioPokemon);
    campoPokemon.addEventListener("change", cambioPokemon);

    campoMovimiento.addEventListener("focus", () => { pintarLista(); abrir(); });
    campoMovimiento.addEventListener("input", () => { pintarLista(); abrir(); });
    campoMovimiento.addEventListener("blur", cerrar);
    campoMovimiento.addEventListener("keydown", evento => { if (evento.key === "Escape") cerrar(); });

    listaMovimientos.addEventListener("mousedown", evento => {
        evento.preventDefault();
        const elemento = evento.target.closest("li[data-nombre]");
        if (!elemento || elegidos.length >= MAXIMO) return;
        elegidos.push(elemento.dataset.nombre);
        campoMovimiento.value = "";
        actualizar();
    });

    // Si desmarcan "Filtrar por Movimiento", se borran las fichas
    casillaMovimiento.addEventListener("change", () => {
        if (!casillaMovimiento.checked) {
            elegidos = [];
            actualizar();
        }
    });

    window.movimientosElegidos = () => [...elegidos];   // lo usa buscador.js

    actualizar();
    cambioPokemon();   // por si el navegador restauró el texto al recargar
})();