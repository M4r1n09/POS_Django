/*$( document ).ready(function() {
    // Handler for .ready() called.
    alert('Todo bien');
  });*/


function eliminarEquipo(id) {
  document.getElementById("id_equipo_eliminar").value = id;
}

function eliminarArea(id) {
  document.getElementById("id_area_eliminar").value = id;
}

function marcarBajado(id) {
  document.getElementById("id_trabajo_materiales").value = id;
}

function editarEquipo(id, area, codigo, descripcion) {
  document.getElementById("id_equipo_editar").value = id;
  document.getElementById("area_editar").value = area;
  document.getElementById("codigo_editar").value = codigo;
  document.getElementById("descripcion_editar").value = descripcion;
}


function eliminarProducto(id) {
  document.getElementById("id_producto_eliminar").value = id;
}
function editarProducto(id, sku, codigo_barras, stock, precio) {
  document.getElementById("id_producto_editar").value = id;
  document.getElementById("sku_editar").value = sku;
  document.getElementById("codigo_barras_editar").value = codigo_barras;
  document.getElementById("stock_editar").value = stock;
  document.getElementById("precio_editar").value = precio;
}

// function editarPersonal(id, nombre, apellido, codigo,telefono, email) {
//   document.getElementById("id_personal_editar").value = id;
//   document.getElementById("nombre_editar").value = nombre;
//   document.getElementById("apellido_editar").value = apellido;
//   document.getElementById("codigo_editar").value = codigo;
//   document.getElementById("telefono_editar").value = telefono;
//   document.getElementById("email_editar").value = email;
// }

// function eliminarPersonal(id) {
//   document.getElementById("id_personal_eliminar").value = id;
// }

// function borrarContent(){
//   document.getElementById("search").value = "";
// }

// function seleccionarCliente(id, nombre){
//  document.getElementById("id_cliente").value = id;
//  document.getElementById("cliente").value = nombre;
// }

// function activarEspera(){
//   const btn = document.getElementById("btn");
//   btn.innerHTML = 'Generando ... <span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>';
//   btn.disabled = true;
// }

// $(document).ready(function () {

//   $('#myTable').DataTable({
//     "language": {
//       "url": "../static/index/js/idiom.json"},
//     "lengthMenu": [[10, 25, 50], [10, 25, 50]],
//     dom: 'Bfrtip',
//     buttons: [
//       { extend: 'csv' },
//       { extend: 'print'},
//     ]
//   });
//   $('#table2').DataTable({
//     "language": {
//       "url": "../static/index/js/idiom.json"},
//     "lengthMenu": [[10, 25, 50], [10, 25, 50]],
//     dom: 'Bfrtip',
//     buttons: [
//       { extend: 'csv' },
//       { extend: 'print'},
//     ]
//   });
//   $('#table3').DataTable({
//     "language": {
//       "url": "../static/index/js/idiom.json"},
//     "lengthMenu": [[10, 25, 50], [10, 25, 50]],
//     dom: 'Bfrtip',
//     buttons: [
//       { extend: 'csv' },
//       { extend: 'print'},
//     ]
//   });
// });
 