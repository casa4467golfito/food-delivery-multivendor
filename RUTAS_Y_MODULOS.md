# Rutas y módulos de Enatega

Inventario de las pantallas que exponen las primeras tres opciones de
`Iniciar-Enatega.bat`. Los grupos de carpetas de Next.js, como `(localized)` y
`(protected)`, no forman parte de la URL. Los parámetros entre corchetes son
valores dinámicos.

## Direcciones locales

| Opción | Aplicación | URL base |
| --- | --- | --- |
| 1 | Web de pedidos | `http://localhost:3000` |
| 2 | Panel multivendedor | `http://localhost:3001` |
| 3 | Panel monovendedor | `http://localhost:3002` |
| API local | Django / GraphQL | `http://127.0.0.1:8000/graphql` |

Las rutas de perfil, pedidos y administración pueden requerir iniciar sesión.
Para una ruta dinámica, reemplaza el parámetro: por ejemplo,
`/category/[slug]` puede abrirse como `/category/1`.

## 1. Web de pedidos

Módulos: inicio y descubrimiento, búsqueda y navegación de catálogo, tiendas y
restaurantes, carrito y pedidos, cuenta de cliente, autenticación, pagos y
contenido informativo.

| Ruta | Pantalla / módulo |
| --- | --- |
| `/` | Inicio |
| `/browse` | Explorar categorías y productos |
| `/category/[slug]` | Categoría |
| `/deals` | Ofertas |
| `/discovery` | Descubrimiento |
| `/product/[foodId]` | Detalle de producto |
| `/restaurants` | Restaurantes |
| `/search/[slug]` | Resultados de búsqueda |
| `/see-all/[slug]` | Listado completo de una sección |
| `/shop-type/[slug]` | Tipo de tienda |
| `/store` | Tiendas |
| `/restaurant/[slug]/[id]` | Detalle de restaurante |
| `/store/[slug]/[id]` | Detalle de tienda |
| `/order/checkout` | Checkout |
| `/order/[id]/tracking` | Seguimiento del pedido |
| `/profile` | Cuenta |
| `/profile/addresses` | Direcciones |
| `/profile/customerTicket` | Soporte / tickets |
| `/profile/favorites` | Favoritos |
| `/profile/getHelp` | Ayuda |
| `/profile/membership` | Membresía |
| `/profile/order-history` | Historial de pedidos |
| `/profile/referral` | Referidos |
| `/profile/settings` | Configuración de cuenta |
| `/profile/vouchers` | Cupones y vouchers |
| `/profile/wallet` | Billetera |
| `/auth/login` | Iniciar sesión |
| `/auth/forgot-password` | Recuperar contraseña |
| `/auth/reset` | Restablecer contraseña |
| `/stripe/cancel` | Pago cancelado |
| `/stripe/pending` | Pago pendiente |
| `/stripe/success` | Pago completado |
| `/mapview/[slug]` | Mapa de tiendas |
| `/restaurantInfo` | Información del restaurante |
| `/rider` | Información para repartidores |
| `/privacy` | Privacidad |
| `/terms` | Términos |
| `/forbidden` | Acceso denegado |
| `/not-found` | Página no encontrada |

## 2. Panel multivendedor

Módulos: autenticación, administración de plataforma, vendedores, tiendas,
productos, pedidos, configuración, zonas, despacho, soporte y finanzas.

| Ruta | Pantalla / módulo |
| --- | --- |
| `/` | Entrada / redirección |
| `/authentication` | Autenticación |
| `/authentication/login` | Iniciar sesión |
| `/authentication/otp` | Verificación OTP |
| `/authentication/sign-up` | Registro |
| `/authentication/verify-email` | Verificar correo |
| `/authentication/verify-phone` | Verificar teléfono |
| `/admin` | Área de administración |
| `/admin/vendor` | Inicio del vendedor |
| `/admin/vendor/dashboard` | Resumen del vendedor |
| `/admin/vendor/profile` | Perfil del vendedor |
| `/admin/vendor/stores` | Tiendas del vendedor |
| `/admin/store` | Área de tienda |
| `/admin/store/dashboard` | Resumen de tienda |
| `/admin/store/coupons` | Cupones de tienda |
| `/admin/store/orders` | Pedidos de tienda |
| `/admin/store/general` | Configuración general |
| `/admin/store/general/location` | Ubicación |
| `/admin/store/general/payment` | Pagos |
| `/admin/store/general/timing` | Horarios |
| `/admin/store/product-management` | Gestión de productos |
| `/admin/store/product-management/add-ons` | Complementos |
| `/admin/store/product-management/category` | Categorías |
| `/admin/store/product-management/food` | Productos / comida |
| `/admin/store/product-management/options` | Opciones |
| `/admin/store/profile` | Perfil de tienda |
| `/admin/store/ratings` | Calificaciones |
| `/admin/store/wallets/earnings` | Ganancias |
| `/admin/store/wallets/transaction-history` | Historial de transacciones |
| `/admin/store/wallets/withdrawal-request` | Solicitudes de retiro |
| `/home` | Inicio de superadministración |
| `/general` | Administración general |
| `/general/riders` | Repartidores |
| `/general/riders/[id]` | Detalle de repartidor |
| `/general/staff` | Personal |
| `/general/stores` | Tiendas |
| `/general/users` | Usuarios |
| `/general/users/user-detail/[id]` | Detalle de usuario |
| `/general/vendors` | Vendedores |
| `/management` | Gestión de plataforma |
| `/management/banners` | Banners |
| `/management/commission-rates` | Comisiones |
| `/management/configurations` | Configuración |
| `/management/coupons` | Cupones |
| `/management/cuisines` | Tipos de cocina |
| `/management/notifications` | Notificaciones |
| `/management/orders` | Pedidos |
| `/management/shop-types` | Tipos de tienda |
| `/management/tippings` | Propinas |
| `/dispatch` | Despacho |
| `/language` | Idiomas |
| `/settings` | Ajustes |
| `/zone` | Zonas de servicio |
| `/audit-logs` | Registro de auditoría |
| `/customerSupport` | Soporte al cliente |
| `/wallet/earnings` | Ganancias de plataforma |
| `/wallet/transaction-history` | Historial financiero |
| `/wallet/withdraw-requests` | Retiros |
| `/forbidden` | Acceso denegado |

## 3. Panel monovendedor

Comparte la administración de plataforma, vendedores y tienda del panel
multivendedor. Incluye además módulos específicos para ofertas, créditos,
referidos y suscripciones.

| Ruta | Pantalla / módulo |
| --- | --- |
| `/` | Entrada / redirección |
| `/authentication` | Autenticación |
| `/authentication/login` | Iniciar sesión |
| `/authentication/otp` | Verificación OTP |
| `/authentication/sign-up` | Registro |
| `/authentication/verify-email` | Verificar correo |
| `/authentication/verify-phone` | Verificar teléfono |
| `/admin` | Área de administración |
| `/admin/vendor` | Inicio del vendedor |
| `/admin/vendor/dashboard` | Resumen del vendedor |
| `/admin/vendor/profile` | Perfil del vendedor |
| `/admin/vendor/stores` | Tiendas del vendedor |
| `/admin/store` | Área de tienda |
| `/admin/store/dashboard` | Resumen de tienda |
| `/admin/store/coupons` | Cupones de tienda |
| `/admin/store/orders` | Pedidos de tienda |
| `/admin/store/general` | Configuración general |
| `/admin/store/general/location` | Ubicación |
| `/admin/store/general/payment` | Pagos |
| `/admin/store/general/timing` | Horarios |
| `/admin/store/product-management` | Gestión de productos |
| `/admin/store/product-management/add-ons` | Complementos |
| `/admin/store/product-management/category` | Categorías |
| `/admin/store/product-management/deals` | Ofertas |
| `/admin/store/product-management/food` | Productos / comida |
| `/admin/store/product-management/options` | Opciones |
| `/admin/store/profile` | Perfil de tienda |
| `/admin/store/ratings` | Calificaciones |
| `/admin/store/wallets/earnings` | Ganancias |
| `/admin/store/wallets/transaction-history` | Historial de transacciones |
| `/admin/store/wallets/withdrawal-request` | Solicitudes de retiro |
| `/home` | Inicio de superadministración |
| `/general` | Administración general |
| `/general/riders` | Repartidores |
| `/general/riders/[id]` | Detalle de repartidor |
| `/general/staff` | Personal |
| `/general/stores` | Tiendas |
| `/general/users` | Usuarios |
| `/general/users/user-detail/[id]` | Detalle de usuario |
| `/general/vendors` | Vendedores |
| `/management` | Gestión de plataforma |
| `/management/banners` | Banners |
| `/management/commission-rates` | Comisiones |
| `/management/configurations` | Configuración |
| `/management/coupons` | Cupones |
| `/management/cuisines` | Tipos de cocina |
| `/management/notifications` | Notificaciones |
| `/management/orders` | Pedidos |
| `/management/shop-types` | Tipos de tienda |
| `/management/tippings` | Propinas |
| `/management/user-credits` | Créditos de usuario |
| `/dispatch` | Despacho |
| `/language` | Idiomas |
| `/settings` | Ajustes |
| `/zone` | Zonas de servicio |
| `/audit-logs` | Registro de auditoría |
| `/customerSupport` | Soporte al cliente |
| `/referral-wallet` | Billetera de referidos |
| `/subscription` | Suscripciones |
| `/wallet/earnings` | Ganancias de plataforma |
| `/wallet/transaction-history` | Historial financiero |
| `/wallet/withdraw-requests` | Retiros |
| `/forbidden` | Acceso denegado |

## API local

El backend expone GraphQL en `/graphql` (también `/graphql/`). Las operaciones
locales de autenticación incluyen `ownerLogin`, `ownerSession`, `login`,
`createUser`, `restaurantLogin`, `riderLogin`, `emailExist` y `phoneExist`.
El catálogo ofrece descubrimiento, categorías monovendedor, configuración
pública, banners y consultas de restaurantes.

La presencia de una pantalla en este inventario indica que existe una ruta
Next.js; no garantiza que todas las operaciones de administración estén
implementadas en el backend local.
