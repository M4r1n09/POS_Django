function abrirModalEditar(id, nombre, codigoBarras, categoriasSeleccionadas, subcategoriasSeleccionadas, stock, precio) {
    // Rellenar los campos del formulario en el modal
    document.getElementById('editar-producto-id').value = id;
    document.getElementById('editar-nombre').value = nombre;
    document.getElementById('editar-codigo-barras').value = codigoBarras;
    document.getElementById('editar-stock').value = stock;
    document.getElementById('editar-precio').value = precio;

    // Rellenar las categorías seleccionadas
    const categorias = categoriasSeleccionadas.split(','); // Asumiendo que las categorías seleccionadas vienen como una cadena separada por comas
    const subcategorias = subcategoriasSeleccionadas.split(','); // Lo mismo para subcategorías

    const categoriaSelect = document.getElementById('editar-categorias');
    const subcategoriaSelect = document.getElementById('editar-subcategorias');

    // Limpiar selecciones anteriores
    Array.from(categoriaSelect.options).forEach(option => {
        option.selected = categorias.includes(option.value);
    });

    Array.from(subcategoriaSelect.options).forEach(option => {
        option.selected = subcategorias.includes(option.value);
    });
}