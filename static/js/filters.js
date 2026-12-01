const vincularCasilla = (idCasilla, idGrupo) => {
    const casilla = document.getElementById(idCasilla);
    const grupo = document.getElementById(idGrupo);

    const actualizar = () => {
        grupo.disabled = !casilla.checked;
        grupo.classList.toggle("oculto", !casilla.checked);
        if (!casilla.checked) {
            grupo.querySelectorAll("input").forEach(campo => campo.value = "");
        }
    };

    casilla.addEventListener("change", actualizar);
    actualizar(); // estado inicial al cargar la página
};

vincularCasilla("casilla-habilidad", "grupo-habilidad");
vincularCasilla("casilla-movimiento", "caja-movimientos");
