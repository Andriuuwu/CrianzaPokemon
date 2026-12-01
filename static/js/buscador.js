(() => {
    const campoPokemon = document.getElementById("pokemon");
    const listaPokemon = document.getElementById("lista-pokemon");
    const casillaHabilidad = document.getElementById("casilla-habilidad");
    const campoHabilidad = document.getElementById("campo-habilidad");
    const casillaMovimiento = document.getElementById("casilla-movimiento");
    const boton = document.getElementById("boton-buscar");
    const cuerpo = document.getElementById("tabla-body");
    const avisos = document.getElementById("avisos");

    const buscarIdPokemon = () => {
        const valor = campoPokemon.value.trim().toLowerCase();
        const elemento = [...listaPokemon.querySelectorAll("li[data-nombre]")]
            .find(fila => fila.dataset.nombre.toLowerCase() === valor);
        return elemento ? elemento.dataset.id : null;
    };

    const mostrarAvisos = (lineas, esError = false) => {
        avisos.innerHTML = "";
        lineas.forEach(linea => {
            const p = document.createElement("p");
            if (esError) p.className = "error";
            p.textContent = linea;
            avisos.appendChild(p);
        });
    };

    const mostrarErrorEnTabla = texto => {
        cuerpo.innerHTML = "";
        const fila = document.createElement("tr");
        const celda = document.createElement("td");
        celda.colSpan = 3;
        celda.textContent = texto;
        fila.appendChild(celda);
        cuerpo.appendChild(fila);
    };

    const pintarCompatibles = nombres => {
        const detalle = document.getElementById("compatibles");
        detalle.hidden = nombres.length === 0;
        detalle.querySelector("summary").textContent = `Pokémon compatibles (${nombres.length})`;
        document.getElementById("lista-compatibles").textContent = nombres.join(", ");
    };

    const celdaProgenitor = datos => {
        const celda = document.createElement("td");
        const lista = document.createElement("ul");
        lista.className = "datos";
        [
            ["Pokémon", datos.pokemon],
            ["Género", datos.genero],
            ["Habilidad", datos.habilidad],
            ["Movimientos", datos.movimientos.join(", ")],
            ["Objeto", datos.objeto],
        ].forEach(([etiqueta, valor]) => {
            const li = document.createElement("li");
            const fuerte = document.createElement("strong");
            fuerte.textContent = `${etiqueta}: `;
            li.appendChild(fuerte);
            li.appendChild(document.createTextNode(valor));
            lista.appendChild(li);
        });
        celda.appendChild(lista);
        return celda;
    };

    const pintarTabla = parejas => {
        cuerpo.innerHTML = "";
        parejas.forEach((pareja, indice) => {
            const fila = document.createElement("tr");
            // En buscador.js, dentro de pintarTabla:
            const titulo = document.createElement("th");
            titulo.scope = "row";
            titulo.textContent = pareja.metodo
                ? `Opción ${indice + 1} (${pareja.metodo})`
                : `Opción ${indice + 1}`;
            fila.appendChild(titulo);
            fila.appendChild(celdaProgenitor(pareja.progenitor1));

            const celda2 = celdaProgenitor(pareja.progenitor2);
            pareja.notas.forEach(nota => {
                const p = document.createElement("p");
                p.className = "nota";
                p.textContent = nota;
                celda2.appendChild(p);
            });
            fila.appendChild(celda2);
            cuerpo.appendChild(fila);
        });
    };

    boton.addEventListener("click", async () => {
        const id = buscarIdPokemon();
        if (!id) {
            mostrarAvisos(["Elige un Pokémon de la lista."], true);
            return;
        }

        const parametros = new URLSearchParams();
        if (casillaHabilidad.checked && campoHabilidad.value.trim()) {
            parametros.set("habilidad", campoHabilidad.value.trim());
        }
        if (casillaMovimiento.checked && window.movimientosElegidos) {
            window.movimientosElegidos().forEach(m => parametros.append("movimiento", m));
        }

        boton.disabled = true;
        try {
            const respuesta = await fetch(`/api/crianza/${id}?${parametros}`);
            if (!respuesta.ok) throw new Error();
            const datos = await respuesta.json();
            pintarCompatibles([]);
            if (datos.error) {
                mostrarAvisos([datos.error, ...datos.avisos], true);
                mostrarErrorEnTabla(datos.error);
                return;
            }
            mostrarAvisos(datos.avisos);
            pintarTabla(datos.parejas);
            pintarCompatibles(datos.compatibles || []);
        } catch {
            mostrarAvisos(["No se pudo calcular la crianza."], true);
            mostrarErrorEnTabla("No se pudo calcular la crianza.");
        } finally {
            boton.disabled = false;
        }
    });
})();