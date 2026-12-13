# Rutas y módulos de Enatega

Inventario de las pantallas que exponen las primeras tres opciones de
`Iniciar-Enatega.bat`. Los grupos de carpetas de Next.js, como `(localized)` y
`(protected)`, no forman parte de la URL. Los parámetros entre corchetes son
valores dinámicos.

Las tablas incluyen un enlace con la URL completa para abrir cada ruta. Antes
de hacer clic, inicia la aplicación correspondiente desde
`Iniciar-Enatega.bat`.

La cobertura actual del backend Django y las funciones pendientes están
documentadas en [BACKEND_FALTANTES.md](./BACKEND_FALTANTES.md). Los diagramas
paso a paso de secuencia, actividad y proceso están en la carpeta
[diagramas/](./diagramas/README.md).

## Direcciones locales

| Opción | Aplicación | URL base |
| --- | --- | --- |
| 1 | Web de pedidos | [http://localhost:3000](http://localhost:3000/) |
| 2 | Panel multivendedor | [http://localhost:3001](http://localhost:3001/) |
| 3 | Panel monovendedor | [http://localhost:3002](http://localhost:3002/) |
| API local | Django / GraphQL | [http://127.0.0.1:8000/graphql](http://127.0.0.1:8000/graphql) |

Las rutas de perfil, pedidos y administración pueden requerir iniciar sesión.
Los enlaces dinámicos usan valores de ejemplo para que puedas abrir la pantalla;
si el módulo requiere un registro existente, sustituye el ID o slug de ejemplo
por el de un registro real. Para entrar en la API local, primero inicia Django
con la opción 7.

## 1. Web de pedidos

Módulos: inicio y descubrimiento, búsqueda y navegación de catálogo, tiendas y
restaurantes, carrito y pedidos, cuenta de cliente, autenticación, pagos y
contenido informativo.

| Ruta | Abrir en navegador | Pantalla / módulo |
| --- | --- | --- |
| `/` | [http://localhost:3000/](http://localhost:3000/) | Inicio |
| `/browse` | [http://localhost:3000/browse](http://localhost:3000/browse) | Explorar categorías y productos |
| `/category/[slug]` | [http://localhost:3000/category/1](http://localhost:3000/category/1) | Categoría |
| `/deals` | [http://localhost:3000/deals](http://localhost:3000/deals) | Ofertas |
| `/discovery` | [http://localhost:3000/discovery](http://localhost:3000/discovery) | Descubrimiento |
| `/product/[foodId]` | [http://localhost:3000/product/1](http://localhost:3000/product/1) | Detalle de producto |
| `/restaurants` | [http://localhost:3000/restaurants](http://localhost:3000/restaurants) | Restaurantes |
| `/search/[slug]` | [http://localhost:3000/search/pizza](http://localhost:3000/search/pizza) | Resultados de búsqueda |
| `/see-all/[slug]` | [http://localhost:3000/see-all/popular-items](http://localhost:3000/see-all/popular-items) | Listado completo de una sección |
| `/shop-type/[slug]` | [http://localhost:3000/shop-type/restaurant](http://localhost:3000/shop-type/restaurant) | Tipo de tienda |
| `/store` | [http://localhost:3000/store](http://localhost:3000/store) | Tiendas |
| `/restaurant/[slug]/[id]` | [http://localhost:3000/restaurant/demo-restaurant/1](http://localhost:3000/restaurant/demo-restaurant/1) | Detalle de restaurante |
| `/store/[slug]/[id]` | [http://localhost:3000/store/demo-store/1](http://localhost:3000/store/demo-store/1) | Detalle de tienda |
| `/order/checkout` | [http://localhost:3000/order/checkout](http://localhost:3000/order/checkout) | Checkout |
| `/order/[id]/tracking` | [http://localhost:3000/order/1/tracking](http://localhost:3000/order/1/tracking) | Seguimiento del pedido |
| `/profile` | [http://localhost:3000/profile](http://localhost:3000/profile) | Cuenta |
| `/profile/addresses` | [http://localhost:3000/profile/addresses](http://localhost:3000/profile/addresses) | Direcciones |
| `/profile/customerTicket` | [http://localhost:3000/profile/customerTicket](http://localhost:3000/profile/customerTicket) | Soporte / tickets |
| `/profile/favorites` | [http://localhost:3000/profile/favorites](http://localhost:3000/profile/favorites) | Favoritos |
| `/profile/getHelp` | [http://localhost:3000/profile/getHelp](http://localhost:3000/profile/getHelp) | Ayuda |
| `/profile/membership` | [http://localhost:3000/profile/membership](http://localhost:3000/profile/membership) | Membresía |
| `/profile/order-history` | [http://localhost:3000/profile/order-history](http://localhost:3000/profile/order-history) | Historial de pedidos |
| `/profile/referral` | [http://localhost:3000/profile/referral](http://localhost:3000/profile/referral) | Referidos |
| `/profile/settings` | [http://localhost:3000/profile/settings](http://localhost:3000/profile/settings) | Configuración de cuenta |
| `/profile/vouchers` | [http://localhost:3000/profile/vouchers](http://localhost:3000/profile/vouchers) | Cupones y vouchers |
| `/profile/wallet` | [http://localhost:3000/profile/wallet](http://localhost:3000/profile/wallet) | Billetera |
| `/auth/login` | [http://localhost:3000/auth/login](http://localhost:3000/auth/login) | Iniciar sesión |
| `/auth/forgot-password` | [http://localhost:3000/auth/forgot-password](http://localhost:3000/auth/forgot-password) | Recuperar contraseña |
| `/auth/reset` | [http://localhost:3000/auth/reset](http://localhost:3000/auth/reset) | Restablecer contraseña |
| `/stripe/cancel` | [http://localhost:3000/stripe/cancel](http://localhost:3000/stripe/cancel) | Pago cancelado |
| `/stripe/pending` | [http://localhost:3000/stripe/pending](http://localhost:3000/stripe/pending) | Pago pendiente |
| `/stripe/success` | [http://localhost:3000/stripe/success](http://localhost:3000/stripe/success) | Pago completado |
| `/mapview/[slug]` | [http://localhost:3000/mapview/restaurants](http://localhost:3000/mapview/restaurants) | Mapa de tiendas |
| `/restaurantInfo` | [http://localhost:3000/restaurantInfo](http://localhost:3000/restaurantInfo) | Información del restaurante |
| `/rider` | [http://localhost:3000/rider](http://localhost:3000/rider) | Información para repartidores |
| `/privacy` | [http://localhost:3000/privacy](http://localhost:3000/privacy) | Privacidad |
| `/terms` | [http://localhost:3000/terms](http://localhost:3000/terms) | Términos |
| `/forbidden` | [http://localhost:3000/forbidden](http://localhost:3000/forbidden) | Acceso denegado |
| `/not-found` | [http://localhost:3000/not-found](http://localhost:3000/not-found) | Página no encontrada |

## 2. Panel multivendedor

Módulos: autenticación, administración de plataforma, vendedores, tiendas,
productos, pedidos, configuración, zonas, despacho, soporte y finanzas.

| Ruta | Abrir en navegador | Pantalla / módulo |
| --- | --- | --- |
| `/` | [http://localhost:3001/](http://localhost:3001/) | Entrada / redirección |
| `/authentication` | [http://localhost:3001/authentication](http://localhost:3001/authentication) | Autenticación |
| `/authentication/login` | [http://localhost:3001/authentication/login](http://localhost:3001/authentication/login) | Iniciar sesión |
| `/authentication/otp` | [http://localhost:3001/authentication/otp](http://localhost:3001/authentication/otp) | Verificación OTP |
| `/authentication/sign-up` | [http://localhost:3001/authentication/sign-up](http://localhost:3001/authentication/sign-up) | Registro |
| `/authentication/verify-email` | [http://localhost:3001/authentication/verify-email](http://localhost:3001/authentication/verify-email) | Verificar correo |
| `/authentication/verify-phone` | [http://localhost:3001/authentication/verify-phone](http://localhost:3001/authentication/verify-phone) | Verificar teléfono |
| `/admin` | [http://localhost:3001/admin](http://localhost:3001/admin) | Área de administración |
| `/admin/vendor` | [http://localhost:3001/admin/vendor](http://localhost:3001/admin/vendor) | Inicio del vendedor |
| `/admin/vendor/dashboard` | [http://localhost:3001/admin/vendor/dashboard](http://localhost:3001/admin/vendor/dashboard) | Resumen del vendedor |
| `/admin/vendor/profile` | [http://localhost:3001/admin/vendor/profile](http://localhost:3001/admin/vendor/profile) | Perfil del vendedor |
| `/admin/vendor/stores` | [http://localhost:3001/admin/vendor/stores](http://localhost:3001/admin/vendor/stores) | Tiendas del vendedor |
| `/admin/store` | [http://localhost:3001/admin/store](http://localhost:3001/admin/store) | Área de tienda |
| `/admin/store/dashboard` | [http://localhost:3001/admin/store/dashboard](http://localhost:3001/admin/store/dashboard) | Resumen de tienda |
| `/admin/store/coupons` | [http://localhost:3001/admin/store/coupons](http://localhost:3001/admin/store/coupons) | Cupones de tienda |
| `/admin/store/orders` | [http://localhost:3001/admin/store/orders](http://localhost:3001/admin/store/orders) | Pedidos de tienda |
| `/admin/store/general` | [http://localhost:3001/admin/store/general](http://localhost:3001/admin/store/general) | Configuración general |
| `/admin/store/general/location` | [http://localhost:3001/admin/store/general/location](http://localhost:3001/admin/store/general/location) | Ubicación |
| `/admin/store/general/payment` | [http://localhost:3001/admin/store/general/payment](http://localhost:3001/admin/store/general/payment) | Pagos |
| `/admin/store/general/timing` | [http://localhost:3001/admin/store/general/timing](http://localhost:3001/admin/store/general/timing) | Horarios |
| `/admin/store/product-management` | [http://localhost:3001/admin/store/product-management](http://localhost:3001/admin/store/product-management) | Gestión de productos |
| `/admin/store/product-management/add-ons` | [http://localhost:3001/admin/store/product-management/add-ons](http://localhost:3001/admin/store/product-management/add-ons) | Complementos |
| `/admin/store/product-management/category` | [http://localhost:3001/admin/store/product-management/category](http://localhost:3001/admin/store/product-management/category) | Categorías |
| `/admin/store/product-management/food` | [http://localhost:3001/admin/store/product-management/food](http://localhost:3001/admin/store/product-management/food) | Productos / comida |
| `/admin/store/product-management/options` | [http://localhost:3001/admin/store/product-management/options](http://localhost:3001/admin/store/product-management/options) | Opciones |
| `/admin/store/profile` | [http://localhost:3001/admin/store/profile](http://localhost:3001/admin/store/profile) | Perfil de tienda |
| `/admin/store/ratings` | [http://localhost:3001/admin/store/ratings](http://localhost:3001/admin/store/ratings) | Calificaciones |
| `/admin/store/wallets/earnings` | [http://localhost:3001/admin/store/wallets/earnings](http://localhost:3001/admin/store/wallets/earnings) | Ganancias |
| `/admin/store/wallets/transaction-history` | [http://localhost:3001/admin/store/wallets/transaction-history](http://localhost:3001/admin/store/wallets/transaction-history) | Historial de transacciones |
| `/admin/store/wallets/withdrawal-request` | [http://localhost:3001/admin/store/wallets/withdrawal-request](http://localhost:3001/admin/store/wallets/withdrawal-request) | Solicitudes de retiro |
| `/home` | [http://localhost:3001/home](http://localhost:3001/home) | Inicio de superadministración |
| `/general` | [http://localhost:3001/general](http://localhost:3001/general) | Administración general |
| `/general/riders` | [http://localhost:3001/general/riders](http://localhost:3001/general/riders) | Repartidores |
| `/general/riders/[id]` | [http://localhost:3001/general/riders/1](http://localhost:3001/general/riders/1) | Detalle de repartidor |
| `/general/staff` | [http://localhost:3001/general/staff](http://localhost:3001/general/staff) | Personal |
| `/general/stores` | [http://localhost:3001/general/stores](http://localhost:3001/general/stores) | Tiendas |
| `/general/users` | [http://localhost:3001/general/users](http://localhost:3001/general/users) | Usuarios |
| `/general/users/user-detail/[id]` | [http://localhost:3001/general/users/user-detail/1](http://localhost:3001/general/users/user-detail/1) | Detalle de usuario |
| `/general/vendors` | [http://localhost:3001/general/vendors](http://localhost:3001/general/vendors) | Vendedores |
| `/management` | [http://localhost:3001/management](http://localhost:3001/management) | Gestión de plataforma |
| `/management/banners` | [http://localhost:3001/management/banners](http://localhost:3001/management/banners) | Banners |
| `/management/commission-rates` | [http://localhost:3001/management/commission-rates](http://localhost:3001/management/commission-rates) | Comisiones |
| `/management/configurations` | [http://localhost:3001/management/configurations](http://localhost:3001/management/configurations) | Configuración |
| `/management/coupons` | [http://localhost:3001/management/coupons](http://localhost:3001/management/coupons) | Cupones |
| `/management/cuisines` | [http://localhost:3001/management/cuisines](http://localhost:3001/management/cuisines) | Tipos de cocina |
| `/management/notifications` | [http://localhost:3001/management/notifications](http://localhost:3001/management/notifications) | Notificaciones |
| `/management/orders` | [http://localhost:3001/management/orders](http://localhost:3001/management/orders) | Pedidos |
| `/management/shop-types` | [http://localhost:3001/management/shop-types](http://localhost:3001/management/shop-types) | Tipos de tienda |
| `/management/tippings` | [http://localhost:3001/management/tippings](http://localhost:3001/management/tippings) | Propinas |
| `/dispatch` | [http://localhost:3001/dispatch](http://localhost:3001/dispatch) | Despacho |
| `/language` | [http://localhost:3001/language](http://localhost:3001/language) | Idiomas |
| `/settings` | [http://localhost:3001/settings](http://localhost:3001/settings) | Ajustes |
| `/zone` | [http://localhost:3001/zone](http://localhost:3001/zone) | Zonas de servicio |
| `/audit-logs` | [http://localhost:3001/audit-logs](http://localhost:3001/audit-logs) | Registro de auditoría |
| `/customerSupport` | [http://localhost:3001/customerSupport](http://localhost:3001/customerSupport) | Soporte al cliente |
| `/wallet/earnings` | [http://localhost:3001/wallet/earnings](http://localhost:3001/wallet/earnings) | Ganancias de plataforma |
| `/wallet/transaction-history` | [http://localhost:3001/wallet/transaction-history](http://localhost:3001/wallet/transaction-history) | Historial financiero |
| `/wallet/withdraw-requests` | [http://localhost:3001/wallet/withdraw-requests](http://localhost:3001/wallet/withdraw-requests) | Retiros |
| `/forbidden` | [http://localhost:3001/forbidden](http://localhost:3001/forbidden) | Acceso denegado |

## 3. Panel monovendedor

Comparte la administración de plataforma, vendedores y tienda del panel
multivendedor. Incluye además módulos específicos para ofertas, créditos,
referidos y suscripciones.

| Ruta | Abrir en navegador | Pantalla / módulo |
| --- | --- | --- |
| `/` | [http://localhost:3002/](http://localhost:3002/) | Entrada / redirección |
| `/authentication` | [http://localhost:3002/authentication](http://localhost:3002/authentication) | Autenticación |
| `/authentication/login` | [http://localhost:3002/authentication/login](http://localhost:3002/authentication/login) | Iniciar sesión |
| `/authentication/otp` | [http://localhost:3002/authentication/otp](http://localhost:3002/authentication/otp) | Verificación OTP |
| `/authentication/sign-up` | [http://localhost:3002/authentication/sign-up](http://localhost:3002/authentication/sign-up) | Registro |
| `/authentication/verify-email` | [http://localhost:3002/authentication/verify-email](http://localhost:3002/authentication/verify-email) | Verificar correo |
| `/authentication/verify-phone` | [http://localhost:3002/authentication/verify-phone](http://localhost:3002/authentication/verify-phone) | Verificar teléfono |
| `/admin` | [http://localhost:3002/admin](http://localhost:3002/admin) | Área de administración |
| `/admin/vendor` | [http://localhost:3002/admin/vendor](http://localhost:3002/admin/vendor) | Inicio del vendedor |
| `/admin/vendor/dashboard` | [http://localhost:3002/admin/vendor/dashboard](http://localhost:3002/admin/vendor/dashboard) | Resumen del vendedor |
| `/admin/vendor/profile` | [http://localhost:3002/admin/vendor/profile](http://localhost:3002/admin/vendor/profile) | Perfil del vendedor |
| `/admin/vendor/stores` | [http://localhost:3002/admin/vendor/stores](http://localhost:3002/admin/vendor/stores) | Tiendas del vendedor |
| `/admin/store` | [http://localhost:3002/admin/store](http://localhost:3002/admin/store) | Área de tienda |
| `/admin/store/dashboard` | [http://localhost:3002/admin/store/dashboard](http://localhost:3002/admin/store/dashboard) | Resumen de tienda |
| `/admin/store/coupons` | [http://localhost:3002/admin/store/coupons](http://localhost:3002/admin/store/coupons) | Cupones de tienda |
| `/admin/store/orders` | [http://localhost:3002/admin/store/orders](http://localhost:3002/admin/store/orders) | Pedidos de tienda |
| `/admin/store/general` | [http://localhost:3002/admin/store/general](http://localhost:3002/admin/store/general) | Configuración general |
| `/admin/store/general/location` | [http://localhost:3002/admin/store/general/location](http://localhost:3002/admin/store/general/location) | Ubicación |
| `/admin/store/general/payment` | [http://localhost:3002/admin/store/general/payment](http://localhost:3002/admin/store/general/payment) | Pagos |
| `/admin/store/general/timing` | [http://localhost:3002/admin/store/general/timing](http://localhost:3002/admin/store/general/timing) | Horarios |
| `/admin/store/product-management` | [http://localhost:3002/admin/store/product-management](http://localhost:3002/admin/store/product-management) | Gestión de productos |
| `/admin/store/product-management/add-ons` | [http://localhost:3002/admin/store/product-management/add-ons](http://localhost:3002/admin/store/product-management/add-ons) | Complementos |
| `/admin/store/product-management/category` | [http://localhost:3002/admin/store/product-management/category](http://localhost:3002/admin/store/product-management/category) | Categorías |
| `/admin/store/product-management/deals` | [http://localhost:3002/admin/store/product-management/deals](http://localhost:3002/admin/store/product-management/deals) | Ofertas |
| `/admin/store/product-management/food` | [http://localhost:3002/admin/store/product-management/food](http://localhost:3002/admin/store/product-management/food) | Productos / comida |
| `/admin/store/product-management/options` | [http://localhost:3002/admin/store/product-management/options](http://localhost:3002/admin/store/product-management/options) | Opciones |
| `/admin/store/profile` | [http://localhost:3002/admin/store/profile](http://localhost:3002/admin/store/profile) | Perfil de tienda |
| `/admin/store/ratings` | [http://localhost:3002/admin/store/ratings](http://localhost:3002/admin/store/ratings) | Calificaciones |
| `/admin/store/wallets/earnings` | [http://localhost:3002/admin/store/wallets/earnings](http://localhost:3002/admin/store/wallets/earnings) | Ganancias |
| `/admin/store/wallets/transaction-history` | [http://localhost:3002/admin/store/wallets/transaction-history](http://localhost:3002/admin/store/wallets/transaction-history) | Historial de transacciones |
| `/admin/store/wallets/withdrawal-request` | [http://localhost:3002/admin/store/wallets/withdrawal-request](http://localhost:3002/admin/store/wallets/withdrawal-request) | Solicitudes de retiro |
| `/home` | [http://localhost:3002/home](http://localhost:3002/home) | Inicio de superadministración |
| `/general` | [http://localhost:3002/general](http://localhost:3002/general) | Administración general |
| `/general/riders` | [http://localhost:3002/general/riders](http://localhost:3002/general/riders) | Repartidores |
| `/general/riders/[id]` | [http://localhost:3002/general/riders/1](http://localhost:3002/general/riders/1) | Detalle de repartidor |
| `/general/staff` | [http://localhost:3002/general/staff](http://localhost:3002/general/staff) | Personal |
| `/general/stores` | [http://localhost:3002/general/stores](http://localhost:3002/general/stores) | Tiendas |
| `/general/users` | [http://localhost:3002/general/users](http://localhost:3002/general/users) | Usuarios |
| `/general/users/user-detail/[id]` | [http://localhost:3002/general/users/user-detail/1](http://localhost:3002/general/users/user-detail/1) | Detalle de usuario |
| `/general/vendors` | [http://localhost:3002/general/vendors](http://localhost:3002/general/vendors) | Vendedores |
| `/management` | [http://localhost:3002/management](http://localhost:3002/management) | Gestión de plataforma |
| `/management/banners` | [http://localhost:3002/management/banners](http://localhost:3002/management/banners) | Banners |
| `/management/commission-rates` | [http://localhost:3002/management/commission-rates](http://localhost:3002/management/commission-rates) | Comisiones |
| `/management/configurations` | [http://localhost:3002/management/configurations](http://localhost:3002/management/configurations) | Configuración |
| `/management/coupons` | [http://localhost:3002/management/coupons](http://localhost:3002/management/coupons) | Cupones |
| `/management/cuisines` | [http://localhost:3002/management/cuisines](http://localhost:3002/management/cuisines) | Tipos de cocina |
| `/management/notifications` | [http://localhost:3002/management/notifications](http://localhost:3002/management/notifications) | Notificaciones |
| `/management/orders` | [http://localhost:3002/management/orders](http://localhost:3002/management/orders) | Pedidos |
| `/management/shop-types` | [http://localhost:3002/management/shop-types](http://localhost:3002/management/shop-types) | Tipos de tienda |
| `/management/tippings` | [http://localhost:3002/management/tippings](http://localhost:3002/management/tippings) | Propinas |
| `/management/user-credits` | [http://localhost:3002/management/user-credits](http://localhost:3002/management/user-credits) | Créditos de usuario |
| `/dispatch` | [http://localhost:3002/dispatch](http://localhost:3002/dispatch) | Despacho |
| `/language` | [http://localhost:3002/language](http://localhost:3002/language) | Idiomas |
| `/settings` | [http://localhost:3002/settings](http://localhost:3002/settings) | Ajustes |
| `/zone` | [http://localhost:3002/zone](http://localhost:3002/zone) | Zonas de servicio |
| `/audit-logs` | [http://localhost:3002/audit-logs](http://localhost:3002/audit-logs) | Registro de auditoría |
| `/customerSupport` | [http://localhost:3002/customerSupport](http://localhost:3002/customerSupport) | Soporte al cliente |
| `/referral-wallet` | [http://localhost:3002/referral-wallet](http://localhost:3002/referral-wallet) | Billetera de referidos |
| `/subscription` | [http://localhost:3002/subscription](http://localhost:3002/subscription) | Suscripciones |
| `/wallet/earnings` | [http://localhost:3002/wallet/earnings](http://localhost:3002/wallet/earnings) | Ganancias de plataforma |
| `/wallet/transaction-history` | [http://localhost:3002/wallet/transaction-history](http://localhost:3002/wallet/transaction-history) | Historial financiero |
| `/wallet/withdraw-requests` | [http://localhost:3002/wallet/withdraw-requests](http://localhost:3002/wallet/withdraw-requests) | Retiros |
| `/forbidden` | [http://localhost:3002/forbidden](http://localhost:3002/forbidden) | Acceso denegado |

## API local

El backend expone GraphQL en `/graphql` (también `/graphql/`). Las operaciones
locales de autenticación incluyen `ownerLogin`, `ownerSession`, `login`,
`createUser`, `restaurantLogin`, `riderLogin`, `emailExist` y `phoneExist`.
El catálogo ofrece descubrimiento, categorías monovendedor, configuración
pública, banners y consultas de restaurantes.

La presencia de una pantalla en este inventario indica que existe una ruta
Next.js; no garantiza que todas las operaciones de administración estén
implementadas en el backend local.
