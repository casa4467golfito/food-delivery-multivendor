# Auditoría de lo que falta en el backend

Revisado el 13 de diciembre de 2026 contra el código de `backend/` y las
operaciones GraphQL que consumen las opciones 1, 2 y 3 de
`Iniciar-Enatega.bat`.

## Resumen

El backend Django actual es un MVP para autenticación de demostración y lectura
de parte del catálogo. **No es todavía el backend completo de Enatega**. La
mayoría de las pantallas administrativas tienen ruta y componentes en Next.js,
pero sus consultas y mutaciones no existen en el esquema Django. Por eso una
pantalla puede abrir y, aun así, no poder guardar ni cargar sus datos.

Los flujos paso a paso por módulo, incluyendo los que aún no tienen API, están
en [diagramas/](./diagramas/README.md).

La API local está en `/graphql` y `/graphql/`. Actualmente no hay API REST,
servidor GraphQL de suscripciones, endpoint de archivos ni webhook de pagos.

### Avance de implementación: direcciones de cliente

Se añadió el modelo persistente `CustomerAddress` y las mutaciones
`createAddress`, `editAddress`, `deleteAddress` y `selectAddress`. El perfil y
las respuestas de login ahora incluyen las direcciones guardadas. La API valida
coordenadas geográficas, UUID, longitudes de campos, sesión de cliente y
propiedad; al crear selecciona la primera dirección, mantiene una selección por
cliente y al borrar la seleccionada elige otra existente.

Validación del hito: `manage.py check`, `makemigrations --check --dry-run` y las
24 pruebas Django pasaron con
SQLite en memoria. PostgreSQL no se pudo validar en este entorno: la conexión
local configurada en `127.0.0.1:5432` rechazó la contraseña. La migración nueva
debe aplicarse al iniciar el backend con `manage.py migrate`.

## Lo que sí está implementado

### Autenticación local

Se persisten cuentas de demostración en `DemoAccount`; las contraseñas se
guardan con hash. Hay login de cliente, tienda, repartidor y administrador
demo, registro de cliente con email/contraseña, consulta de existencia de email
y teléfono, y lectura de la sesión de cliente y administrador.

Google Login verifica un ID token si se configura `GOOGLE_CLIENT_ID`. Sin ese
Client ID no está habilitado. Los códigos de email/SMS no se envían ni se
verifican; Apple Login tampoco está implementado. El refresh token se incluye en
la respuesta de login, pero no existe una mutación para renovarlo ni cerrar
sesión. El campo `permissions` de la sesión está vacío.

### Lectura de configuración y catálogo

Estas son **todas las consultas raíz** definidas actualmente por el esquema
Django:

`ownerSession`, `profile`, `singleVendorDiscovery`,
`getCategoryItemsSingleVendor`, `publicConfiguration`, `configuration`,
`banners`, `attachedCuisines`, `nearByRestaurantsCuisines`,
`nearByRestaurantsPreview`, `mostOrderedRestaurantsPreview`,
`topRatedVendorsPreview`, `recentOrderRestaurantsPreview`,
`fetchAllShopTypes` y `zones`.

Hay modelos y datos demo para configuración, restaurantes, categorías,
productos, variaciones, ofertas, banners, cocinas, tipos de tienda y zonas.
`profile` y el payload de login devuelven las direcciones persistidas del
cliente; favoritos siguen vacíos. La consulta `recentOrderRestaurantsPreview`
existe, pero siempre devuelve una lista vacía.
El catálogo no tiene mutaciones de administración: los modelos existentes no
significan que la API pueda crearlos o editarlos.

### Mutaciones actuales

Estas son **todas las mutaciones raíz** definidas actualmente:
`ownerLogin`, `login`, `createUser`, `restaurantLogin`, `riderLogin`,
`emailExist`, `phoneExist`, `metricsGeneral`, `createAddress`, `editAddress`,
`deleteAddress` y `selectAddress`.

El esquema no define ninguna suscripción. Por lo tanto, cualquier operación del
frontend que solicite otra consulta, mutación o suscripción raíz no está
implementada en esta API, aunque su pantalla y su documento GraphQL existan.

## Trabajo pendiente

| Prioridad | Área | Qué falta en Django | Operaciones que ya pide el frontend |
| --- | --- | --- | --- |
| P0 | Detalle y búsqueda del catálogo | Consultar restaurante y producto por ID/slug; buscar productos en todos los modos; categorías/subcategorías generales; similares, relacionados y populares. | `RestaurantByIdAndSlug`, `GetFoodDetails`, `SearchSingleVendorFoods`, `GetSimilarFoods`, `RelatedItems`, `PopularItems`, `subCategories`. |
| P0 | Direcciones y perfil | **Direcciones persistentes y CRUD/select implementados.** Falta actualizar perfil y preferencias, favoritos reales y completar el perfil monovendedor. | `UpdateUser`, `SingleVendorProfile`; favoritos. |
| P0 | Carrito y cálculo | Carrito persistente por usuario; agregar/quitar/actualizar artículos y opciones; validar stock; calcular subtotal, impuestos, entrega, propina, descuentos y mínimo de compra en servidor. | `GetUserCart`, `UserCartData`, `ClearCart`, `UpdateUserCartCount`, `CalculateCheckout`, `Coupon`. |
| P0 | Checkout y pedidos | Modelos de pedido y líneas; crear pedido de forma transaccional; guardar dirección y precios; cancelar; consultar pedidos activos, anteriores, detalle y seguimiento. | `PlaceOrder`, `SingleVendorPlaceOrder`, `AbortOrder`, `Orders`, `GetUsersActiveOrders`, `GetUsersPastOrders`, `SingleVendorOrderDetailsPage`, `SingleVendorOrderTracking`. |
| P0 | Pagos | Integración real con Stripe/PayPal; crear y confirmar pagos; verificar firmas de webhook; registrar reembolsos y estados sin confiar en el importe enviado por el cliente. | Checkout, `SingleVendorPaymentSuccess` y flujos de pago de la web. |
| P1 | Administración de tiendas | CRUD y permisos para vendedores, tiendas, personal, usuarios y repartidores; asociación segura de una cuenta a sus tiendas. | `CreateVendor`, `EditVendor`, `DeleteVendor`, `CreateRestaurant`, `EditRestaurant`, `CreateStaff`, `CreateRider`, `GetVendor`, `RestaurantByOwner`, `UsersPaginated`, `StaffsPaginated`, `RidersPaginated`. |
| P1 | Administración de catálogo | CRUD de categorías, subcategorías, productos, variaciones/precios, opciones y complementos; validación y control de disponibilidad. | `CreateFood`, `EditFood`, `DeleteFood`, `CreateCategory`, `EditCategory`, `DeleteCategory`, `CreateOptions`, `CreateAddons`, `CreatePriceForProduct`, `UpdateFoodOutOfStock`. |
| P1 | Operación de pedidos | Listados y filtros para plataforma/tienda; transición válida de estados; asignación y cambio de repartidor; despacho y cálculo de zonas/tiempos. | `GetActiveOrders`, `allOrdersPaginated`, `ordersByRestId`, `UpdateStatus`, `AssignRider`, `OrderFilterOptions`, `RidersByZone`. |
| P1 | Actualizaciones en vivo | WebSockets y autenticación de suscripciones para pedidos, despacho, ubicación del repartidor y mensajes. El endpoint actual usa `GraphQLView` HTTP y no implementa ninguna suscripción. | `SubscriptionOrder`, `SubscriptionDispatcher`, `SubscriptionOrderTracking`, `RiderUpdated`, `SubscriptionRiderLocation`. |
| P1 | Cupones y promociones | Crear/editar/borrar y validar cupones; reglas de elegibilidad, vigencia, límites y uso; CRUD de ofertas y banners. | `CreateCoupon`, `editCoupon`, `DeleteCoupon`, `createRestaurantCoupon`, `CreateFoodDeal`, `UpdateFoodDeal`, `CreateBanner`, `editBanner`, `DeleteBanner`. |
| P1 | Zonas y configuración | CRUD de zonas, horarios, ubicación, tarifas y opciones de entrega; actualizar configuración desde el panel con validación y permisos. Hoy se leen zonas/configuración, pero no hay mutaciones para administrarlas. | `CreateZone`, `EditZone`, `DeleteZone`, `UpdateTimings`, `updateDeliveryBoundsAndLocation`, `UpdateDeliveryOptions`, `SAVE_APP_CONFIGURATION`, `SAVE_CURRENCY_CONFIGURATION`. |
| P2 | Finanzas | Cálculo y liquidación de comisiones; libro contable; billeteras; historial y solicitudes de retiro con aprobación y trazabilidad. | `GetEarning`, `TransactionHistory`, `WithdrawRequests`, `CreateWithdrawRequest`, `UpdateWithdrawRequest`, `UpdateCommission`. |
| P2 | Opiniones y soporte | Guardar reseñas/calificaciones; tickets y mensajes persistentes; permisos por cliente/tienda/administrador; chat en tiempo real. | `GetReviewsByRestaurant`, `ReviewOrder`, `CreateSupportTicket`, `GetSingleSupportTicket`, `GetTicketMessages`, `CreateMessage`, `SendChatMessage`. |
| P2 | Funciones adicionales | Notificaciones push/email/SMS, referidos, créditos, membresías/suscripciones, propinas, auditoría y reportes/dashboards con datos reales. | `SendNotificationUser`, `GetMyReferralCode`, `GetAllUserCredits`, `GiveUserCredits`, `GetAllSubscriptionPlans`, `CreateSubscription`, `CreateTipping`, `AuditLogs`, consultas `GetDashboard*`. |
| P2 | Archivos e imágenes | Subida segura, almacenamiento y entrega de imágenes; límites, tipos permitidos y autorización. Los modelos actuales guardan URLs, pero no hay endpoint de subida. | `UploadImageToS3` y formularios de carga del panel. |

Las operaciones citadas son nombres encontrados en las consultas/mutaciones de
los clientes. Que el cliente tenga una operación no implica que Django la
exponga. Los ejemplos no reemplazan el inventario completo del frontend.

## Datos que hay que modelar para completar el flujo

Como mínimo, además de ampliar los modelos de catálogo existentes, hacen falta
entidades persistentes para carritos, pedidos y líneas de pedido, pagos,
cupones/usos, favoritos, reseñas, asignaciones y ubicación de repartidor,
personal/permisos, tickets/mensajes y movimientos financieros. Las direcciones
de clientes ya tienen persistencia; referidos, créditos y suscripciones se
pueden añadir después del flujo principal.

Los importes, descuentos, comisiones, permisos y cambios de estado deben
validarse en el servidor. No se debe aceptar como fuente de verdad el precio,
el rol, el estado del pedido ni el total calculado por el navegador.

## Requisitos para producción

- Sustituir cuentas y permisos demo por autenticación y autorización completas
  por rol, tienda y recurso; completar renovación/revocación de sesión y
  recuperación de contraseña.
- Integrar proveedores reales de email, SMS/OTP, pagos, almacenamiento de
  imágenes y notificaciones. Google necesita credenciales configuradas;
  mantener Apple Login como pendiente hasta integrarlo.
- Implementar suscripciones con WebSockets si se mantienen los clientes
  actuales, o cambiar los clientes a un mecanismo HTTP compatible.
- Añadir límites de solicitudes, auditoría útil, registros/monitorización,
  secretos de producción, copias de seguridad y pruebas de autorización y
  concurrencia.
- Completar pruebas de integración para cada flujo antes de habilitarlo en las
  pantallas.

## Orden recomendado de implementación

1. Definir usuarios, roles/permisos, direcciones y catálogo editable.
2. Terminar el flujo cliente: detalle, carrito, cálculo, dirección y pedido.
3. Integrar pagos y las consultas de historial/seguimiento.
4. Habilitar paneles para gestionar catálogo, tiendas, pedidos y despacho.
5. Añadir tiempo real, finanzas, soporte, notificaciones y funciones de
   fidelización.
6. Endurecer configuración de producción y completar pruebas de integración.

## Alcance de esta auditoría

Esta lista describe diferencias entre el esquema Django actual y las
operaciones que aparecen en los clientes de las opciones 1, 2 y 3. No declara
que cada módulo del frontend esté completo ni que todas sus pantallas ya puedan
funcionar. Las apps móviles comparten parte de estas carencias, especialmente
pedidos, perfil, pagos y suscripciones en tiempo real.
