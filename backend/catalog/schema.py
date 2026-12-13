from math import asin, cos, radians, sin, sqrt

import graphene
from django.conf import settings
from django.db.models import Count, Prefetch, Q
from graphene.types.generic import GenericScalar
from graphql import GraphQLError

from .models import (
    Banner,
    Category,
    Cuisine,
    DeliveryZone,
    Product,
    ProductDeal,
    ProductVariation,
    Restaurant,
    ShopType as StoreShopType,
    StoreConfiguration,
)


class DealType(graphene.ObjectType):
    id = graphene.ID()
    discount_type = graphene.String(name="discountType")
    discount_value = graphene.Float(name="discountValue")
    is_active = graphene.Boolean(name="isActive")


class ProductVariationType(graphene.ObjectType):
    id = graphene.ID()
    title = graphene.String()
    price = graphene.Float()
    is_out_of_stock = graphene.Boolean(name="isOutOfStock")
    deal = graphene.Field(DealType)

    @staticmethod
    def resolve_deal(parent, _info):
        deal = getattr(parent, "deal", None)
        return deal if deal and deal.is_active else None


class ProductType(graphene.ObjectType):
    id = graphene.ID()
    title = graphene.String()
    description = graphene.String()
    image = graphene.String()
    category_id = graphene.ID(name="categoryId")
    is_out_of_stock = graphene.Boolean(name="isOutOfStock")
    variations = graphene.List(ProductVariationType)

    @staticmethod
    def resolve_variations(parent, _info):
        prefetched = getattr(parent, "active_variations", None)
        if prefetched is not None:
            return prefetched
        return (
            parent.variations.filter(is_active=True)
            .select_related("deal")
            .order_by("sort_order", "id")
        )


class CategoryPaginationType(graphene.ObjectType):
    total_items = graphene.Int(name="totalItems")
    has_more = graphene.Boolean(name="hasMore")


class CategoryType(graphene.ObjectType):
    id = graphene.ID()
    name = graphene.String()
    icon = graphene.String()
    image = graphene.String()
    description = graphene.String()
    item_count = graphene.Int(name="itemCount")
    view_type = graphene.String(name="viewType")
    pagination = graphene.Field(CategoryPaginationType)
    items = graphene.List(ProductType)

    @staticmethod
    def resolve_item_count(parent, _info):
        if hasattr(parent, "active_item_count"):
            return parent.active_item_count
        return parent.products.filter(is_active=True).count()

    @staticmethod
    def resolve_pagination(parent, _info):
        total_items = CategoryType.resolve_item_count(parent, _info)
        preview_limit = getattr(parent, "preview_limit", 10)
        return CategoryPaginationType(
            total_items=total_items,
            has_more=total_items > preview_limit,
        )

    @staticmethod
    def resolve_items(parent, _info):
        products = getattr(parent, "active_products", None)
        if products is None:
            products = list(
                parent.products.filter(is_active=True)
                .prefetch_related(
                    Prefetch(
                        "variations",
                        queryset=ProductVariation.objects.filter(
                            is_active=True
                        ).select_related("deal"),
                        to_attr="active_variations",
                    )
                )
                .order_by("sort_order", "title")
            )
        return products[: getattr(parent, "preview_limit", 10)]


class SingleVendorCategoryPaginationType(graphene.ObjectType):
    current_page = graphene.Int(name="currentPage")
    total_pages = graphene.Int(name="totalPages")
    total_items = graphene.Int(name="totalItems")
    has_more = graphene.Boolean(name="hasMore")


class SingleVendorCategoryItemsType(graphene.ObjectType):
    category_id = graphene.ID(name="categoryId")
    category_name = graphene.String(name="categoryName")
    items = graphene.List(ProductType)
    pagination = graphene.Field(SingleVendorCategoryPaginationType)


class BannerType(graphene.ObjectType):
    id = graphene.ID(name="_id")
    title = graphene.String()
    description = graphene.String()
    action = graphene.String()
    screen = graphene.String()
    file = graphene.String()
    parameters = GenericScalar()
    button_text = graphene.String(name="buttonText")
    slug = graphene.String()
    shop_type = graphene.String(name="shopType")


class RestaurantLocationType(graphene.ObjectType):
    coordinates = graphene.List(graphene.Float)

    @staticmethod
    def resolve_coordinates(parent, _info):
        return parent.get("coordinates", [])


class OpeningTimeSlotType(graphene.ObjectType):
    start_time = graphene.List(graphene.String, name="startTime")
    end_time = graphene.List(graphene.String, name="endTime")

    @staticmethod
    def resolve_start_time(parent, _info):
        return parent.get("startTime", parent.get("start_time", []))

    @staticmethod
    def resolve_end_time(parent, _info):
        return parent.get("endTime", parent.get("end_time", []))


class OpeningTimeType(graphene.ObjectType):
    day = graphene.String()
    times = graphene.List(OpeningTimeSlotType)

    @staticmethod
    def resolve_day(parent, _info):
        return parent.get("day", "")

    @staticmethod
    def resolve_times(parent, _info):
        return parent.get("times", [])


class RestaurantPreviewType(graphene.ObjectType):
    class Meta:
        name = "RestaurantPreview"

    id = graphene.ID(name="_id")
    name = graphene.String()
    image = graphene.String()
    logo = graphene.String()
    slug = graphene.String()
    shop_type = graphene.String(name="shopType")
    minimum_order = graphene.Float(name="minimumOrder")
    delivery_time = graphene.Int(name="deliveryTime")
    location = graphene.Field(RestaurantLocationType)
    review_average = graphene.Float(name="reviewAverage")
    cuisines = graphene.List(graphene.String)
    opening_times = graphene.List(OpeningTimeType, name="openingTimes")
    is_available = graphene.Boolean(name="isAvailable")
    is_active = graphene.Boolean(name="isActive")

    @staticmethod
    def resolve_location(parent, _info):
        return parent.location or {"coordinates": []}

    @staticmethod
    def resolve_cuisines(parent, _info):
        return list(parent.cuisines.order_by("name").values_list("name", flat=True))

    @staticmethod
    def resolve_opening_times(parent, _info):
        return parent.opening_times or []


class RestaurantCarouselPreviewType(RestaurantPreviewType):
    class Meta:
        name = "RestaurantCarouselPreview"


class RestaurantsPreviewType(graphene.ObjectType):
    restaurants = graphene.List(RestaurantPreviewType)


class CuisineType(graphene.ObjectType):
    id = graphene.ID(name="_id")
    name = graphene.String()
    description = graphene.String()
    image = graphene.String()
    shop_type = graphene.String(name="shopType")


class ShopTypeData(graphene.ObjectType):
    id = graphene.ID(name="_id")
    image = graphene.String()
    name = graphene.String()
    slug = graphene.String()


class ShopTypesResult(graphene.ObjectType):
    data = graphene.List(ShopTypeData)


class ZoneLocationType(graphene.ObjectType):
    coordinates = GenericScalar()


class DeliveryZoneType(graphene.ObjectType):
    id = graphene.ID(name="_id")
    title = graphene.String()
    description = graphene.String()
    location = graphene.Field(ZoneLocationType)
    is_active = graphene.Boolean(name="isActive")

    @staticmethod
    def resolve_location(parent, _info):
        return parent.location or {"coordinates": []}


class DealSectionType(graphene.ObjectType):
    items = graphene.List(ProductType)
    total_count = graphene.Int(name="totalCount")
    has_more = graphene.Boolean(name="hasMore")


class DealsType(graphene.ObjectType):
    limited_time = graphene.Field(DealSectionType, name="limitedTime")
    weekly = graphene.Field(DealSectionType)
    new_offers = graphene.Field(DealSectionType, name="newOffers")


class SingleVendorDiscoveryType(graphene.ObjectType):
    catalog_version = graphene.String(name="catalogVersion")
    banners = graphene.List(BannerType)
    categories = graphene.List(CategoryType)
    deals = graphene.Field(DealsType)


class PublicConfigurationType(graphene.ObjectType):
    id = graphene.ID(name="_id")
    currency = graphene.String()
    currency_symbol = graphene.String(name="currencySymbol")
    delivery_rate = graphene.Float(name="deliveryRate")
    twilio_enabled = graphene.Boolean(name="twilioEnabled")
    publishable_key = graphene.String(name="publishableKey")
    web_client_id = graphene.String(name="webClientID")
    web_amplitude_api_key = graphene.String(name="webAmplitudeApiKey")
    google_map_libraries = graphene.String(name="googleMapLibraries")
    google_color = graphene.String(name="googleColor")
    web_sentry_url = graphene.String(name="webSentryUrl")
    client_id = graphene.String(name="clientId")
    app_amplitude_api_key = graphene.String(name="appAmplitudeApiKey")
    customer_app_sentry_url = graphene.String(name="customerAppSentryUrl")
    firebase_key = graphene.String(name="firebaseKey")
    auth_domain = graphene.String(name="authDomain")
    project_id = graphene.String(name="projectId")
    storage_bucket = graphene.String(name="storageBucket")
    msg_sender_id = graphene.String(name="msgSenderId")
    app_id = graphene.String(name="appId")
    terms_and_conditions = graphene.String(name="termsAndConditions")
    privacy_policy = graphene.String(name="privacyPolicy")
    skip_mobile_verification = graphene.Boolean(name="skipMobileVerification")
    skip_email_verification = graphene.Boolean(name="skipEmailVerification")
    cost_type = graphene.String(name="costType")

    @staticmethod
    def resolve_web_client_id(parent, _info):
        return settings.GOOGLE_CLIENT_ID or parent.web_client_id


def _product_queryset():
    return (
        Product.objects.filter(is_active=True)
        .order_by("sort_order", "title")
        .prefetch_related(
            Prefetch(
                "variations",
                queryset=ProductVariation.objects.filter(
                    is_active=True
                ).select_related("deal"),
                to_attr="active_variations",
            )
        )
    )


def _deal_section(section, limit):
    products = (
        Product.objects.filter(
            is_active=True,
            variations__is_active=True,
            variations__deal__is_active=True,
            variations__deal__section=section,
        )
        .distinct()
        .order_by("sort_order", "title")
        .prefetch_related(
            Prefetch(
                "variations",
                queryset=ProductVariation.objects.filter(
                    is_active=True
                ).select_related("deal"),
                to_attr="active_variations",
            )
        )
    )
    total_count = products.count()
    return DealSectionType(
        items=list(products[:limit]),
        total_count=total_count,
        has_more=total_count > limit,
    )


def _restaurants_for_shop(shop_type=None):
    restaurants = Restaurant.objects.filter(is_active=True).prefetch_related(
        "cuisines"
    )
    if shop_type:
        restaurants = restaurants.filter(shop_type__iexact=shop_type.strip())
    return restaurants


def _distance_km(restaurant, latitude, longitude):
    coordinates = (restaurant.location or {}).get("coordinates", [])
    if len(coordinates) != 2:
        return float("inf")
    try:
        restaurant_longitude, restaurant_latitude = map(float, coordinates)
    except (TypeError, ValueError):
        return float("inf")

    latitude_delta = radians(restaurant_latitude - latitude)
    longitude_delta = radians(restaurant_longitude - longitude)
    distance = (
        sin(latitude_delta / 2) ** 2
        + cos(radians(latitude))
        * cos(radians(restaurant_latitude))
        * sin(longitude_delta / 2) ** 2
    )
    return 6371 * 2 * asin(sqrt(distance))


def _restaurant_page(restaurants, page, limit):
    page = max(1, page or 1)
    limit = max(1, min(limit or 10, 50))
    start = (page - 1) * limit
    return restaurants[start : start + limit]


class CatalogQuery(graphene.ObjectType):
    single_vendor_discovery = graphene.Field(
        SingleVendorDiscoveryType,
        preview_limit=graphene.Int(name="previewLimit"),
        deal_limit=graphene.Int(name="dealLimit"),
    )
    get_category_items_single_vendor = graphene.Field(
        SingleVendorCategoryItemsType,
        category_id=graphene.ID(required=True, name="categoryId"),
        skip=graphene.Int(default_value=0),
        limit=graphene.Int(default_value=24),
        search=graphene.String(),
    )
    public_configuration = graphene.Field(PublicConfigurationType)
    configuration = graphene.Field(PublicConfigurationType)
    banners = graphene.List(BannerType)
    attached_cuisines = graphene.List(CuisineType)
    near_by_restaurants_cuisines = graphene.List(
        CuisineType,
        latitude=graphene.Float(),
        longitude=graphene.Float(),
        shop_type=graphene.String(name="shopType"),
    )
    near_by_restaurants_preview = graphene.Field(
        RestaurantsPreviewType,
        latitude=graphene.Float(),
        longitude=graphene.Float(),
        page=graphene.Int(),
        limit=graphene.Int(),
        shop_type=graphene.String(name="shopType"),
    )
    most_ordered_restaurants_preview = graphene.List(
        RestaurantCarouselPreviewType,
        latitude=graphene.Float(),
        longitude=graphene.Float(),
        page=graphene.Int(),
        limit=graphene.Int(),
        shop_type=graphene.String(name="shopType"),
    )
    top_rated_vendors_preview = graphene.List(
        RestaurantCarouselPreviewType,
        latitude=graphene.Float(),
        longitude=graphene.Float(),
    )
    recent_order_restaurants_preview = graphene.List(
        RestaurantCarouselPreviewType,
        latitude=graphene.Float(),
        longitude=graphene.Float(),
    )
    fetch_all_shop_types = graphene.Field(ShopTypesResult)
    zones = graphene.List(DeliveryZoneType)

    @staticmethod
    def resolve_single_vendor_discovery(
        _root, _info, preview_limit=10, deal_limit=20
    ):
        preview_limit = max(0, min(preview_limit or 10, 50))
        deal_limit = max(0, min(deal_limit or 20, 50))

        categories = (
            Category.objects.filter(is_active=True, restaurant__isnull=True)
            .annotate(
                active_item_count=Count(
                    "products", filter=Q(products__is_active=True)
                )
            )
            .order_by("sort_order", "name")
            .prefetch_related(
                Prefetch(
                    "products",
                    queryset=_product_queryset(),
                    to_attr="active_products",
                )
            )
        )
        for category in categories:
            category.preview_limit = preview_limit

        configuration = StoreConfiguration.objects.filter(pk=1).first()
        if configuration is None:
            configuration = StoreConfiguration()

        return SingleVendorDiscoveryType(
            catalog_version=configuration.catalog_version,
            banners=Banner.objects.filter(is_active=True),
            categories=categories,
            deals=DealsType(
                limited_time=_deal_section(
                    ProductDeal.Section.LIMITED_TIME, deal_limit
                ),
                weekly=_deal_section(ProductDeal.Section.WEEKLY, deal_limit),
                new_offers=_deal_section(
                    ProductDeal.Section.NEW_OFFERS, deal_limit
                ),
            ),
        )

    @staticmethod
    def resolve_get_category_items_single_vendor(
        _root, _info, category_id, skip=0, limit=24, search=None
    ):
        try:
            category_pk = int(category_id)
        except (TypeError, ValueError) as error:
            raise GraphQLError(
                "Category ID must be an integer.",
                extensions={"code": "BAD_USER_INPUT"},
            ) from error

        category = Category.objects.filter(
            pk=category_pk,
            is_active=True,
            restaurant__isnull=True,
        ).first()
        if category is None:
            return None

        limit = max(1, min(limit or 24, 50))
        offset = max(skip or 0, 0)
        products = category.products.filter(is_active=True)
        if search and search.strip():
            products = products.filter(
                Q(title__icontains=search.strip())
                | Q(description__icontains=search.strip())
            )

        total_items = products.count()
        items = list(
            products.order_by("sort_order", "title")
            .prefetch_related(
                Prefetch(
                    "variations",
                    queryset=ProductVariation.objects.filter(
                        is_active=True
                    ).select_related("deal"),
                    to_attr="active_variations",
                )
            )[offset : offset + limit]
        )
        total_pages = (total_items + limit - 1) // limit

        return SingleVendorCategoryItemsType(
            category_id=str(category.pk),
            category_name=category.name,
            items=items,
            pagination=SingleVendorCategoryPaginationType(
                current_page=offset // limit + 1,
                total_pages=total_pages,
                total_items=total_items,
                has_more=offset + len(items) < total_items,
            ),
        )

    @staticmethod
    def resolve_public_configuration(_root, _info):
        configuration = StoreConfiguration.objects.filter(pk=1).first()
        return configuration or StoreConfiguration()

    resolve_configuration = resolve_public_configuration

    @staticmethod
    def resolve_banners(_root, _info):
        return Banner.objects.filter(is_active=True)

    @staticmethod
    def resolve_attached_cuisines(_root, _info):
        return Cuisine.objects.filter(restaurants__is_active=True).distinct()

    @staticmethod
    def resolve_near_by_restaurants_cuisines(
        _root, _info, latitude=None, longitude=None, shop_type=None
    ):
        restaurants = _restaurants_for_shop(shop_type)
        return Cuisine.objects.filter(restaurants__in=restaurants).distinct()

    @staticmethod
    def resolve_near_by_restaurants_preview(
        _root, _info, latitude=None, longitude=None, page=1, limit=10, shop_type=None
    ):
        restaurants = list(_restaurants_for_shop(shop_type))
        if latitude is not None and longitude is not None:
            restaurants.sort(
                key=lambda restaurant: _distance_km(
                    restaurant, latitude, longitude
                )
            )
        return RestaurantsPreviewType(
            restaurants=_restaurant_page(restaurants, page, limit)
        )

    @staticmethod
    def resolve_most_ordered_restaurants_preview(
        _root, _info, latitude=None, longitude=None, page=1, limit=10, shop_type=None
    ):
        restaurants = list(
            _restaurants_for_shop(shop_type).order_by("-order_count", "name")
        )
        return _restaurant_page(restaurants, page, limit)

    @staticmethod
    def resolve_top_rated_vendors_preview(
        _root, _info, latitude=None, longitude=None
    ):
        return _restaurants_for_shop().order_by("-review_average", "name")[:10]

    @staticmethod
    def resolve_recent_order_restaurants_preview(
        _root, _info, latitude=None, longitude=None
    ):
        return []

    @staticmethod
    def resolve_fetch_all_shop_types(_root, _info):
        return ShopTypesResult(
            data=StoreShopType.objects.filter(is_active=True)
        )

    @staticmethod
    def resolve_zones(_root, _info):
        return DeliveryZone.objects.all()
