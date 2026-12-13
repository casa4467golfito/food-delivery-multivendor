from graphene_django.utils.testing import GraphQLTestCase

from .models import (
    Banner,
    Category,
    Cuisine,
    DeliveryZone,
    Product,
    ProductDeal,
    ProductVariation,
    Restaurant,
    ShopType,
    StoreConfiguration,
)


class SingleVendorDiscoveryTests(GraphQLTestCase):
    GRAPHQL_URL = "/graphql"

    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(
            name="Burgers",
            slug="burgers",
            description="Burgers made to order.",
        )
        cls.product = Product.objects.create(
            category=cls.category,
            title="Classic Burger",
            slug="classic-burger",
            description="A house favorite.",
        )
        cls.variation = ProductVariation.objects.create(
            product=cls.product,
            title="Regular",
            price="9.50",
        )
        ProductDeal.objects.create(
            variation=cls.variation,
            title="Weekly offer",
            section=ProductDeal.Section.WEEKLY,
            discount_type=ProductDeal.DiscountType.PERCENTAGE,
            discount_value="10.00",
        )
        Banner.objects.create(title="Welcome", file="https://example.com/banner.png")
        StoreConfiguration.objects.create(
            currency="USD",
            currency_symbol="$",
            delivery_rate="2.50",
        )
        restaurant = Restaurant.objects.create(
            name="Multi-vendor restaurant",
            slug="multi-vendor-restaurant",
        )
        Category.objects.create(
            restaurant=restaurant,
            name="Restaurant menu",
            slug="restaurant-menu",
        )

    def test_discovery_returns_categories_products_deals_and_banners(self):
        response = self.query(
            """
            query {
              singleVendorDiscovery(previewLimit: 1, dealLimit: 1) {
                catalogVersion
                banners { _id title file }
                categories {
                  id name itemCount
                  pagination { totalItems hasMore }
                  items {
                    id title categoryId
                    variations {
                      id title price isOutOfStock
                      deal { id discountType discountValue isActive }
                    }
                  }
                }
                deals {
                  limitedTime { totalCount hasMore }
                  weekly {
                    totalCount hasMore
                    items { id title categoryId }
                  }
                  newOffers { totalCount hasMore }
                }
              }
            }
            """
        )

        self.assertResponseNoErrors(response)
        discovery = response.json()["data"]["singleVendorDiscovery"]
        category = discovery["categories"][0]
        self.assertEqual(category["name"], "Burgers")
        self.assertEqual(category["items"][0]["title"], "Classic Burger")
        self.assertEqual(category["pagination"]["totalItems"], 1)
        self.assertFalse(category["pagination"]["hasMore"])
        self.assertEqual(
            category["items"][0]["variations"][0]["deal"]["discountType"],
            "PERCENTAGE",
        )
        self.assertEqual(
            discovery["deals"]["weekly"]["items"][0]["title"], "Classic Burger"
        )
        self.assertEqual(discovery["banners"][0]["title"], "Welcome")

    def test_discovery_excludes_restaurant_categories(self):
        response = self.query(
            """
            query {
              singleVendorDiscovery {
                categories { name }
              }
            }
            """
        )

        self.assertResponseNoErrors(response)
        categories = response.json()["data"]["singleVendorDiscovery"]["categories"]
        self.assertEqual([category["name"] for category in categories], ["Burgers"])

    def test_category_items_match_web_query_and_support_pagination(self):
        Product.objects.create(
            category=self.category,
            title="Veggie Burger",
            slug="veggie-burger",
            description="A plant-based burger.",
        )
        query = """
            query CategoryItems(
              $categoryId: ID!, $skip: Int, $limit: Int, $search: String
            ) {
              getCategoryItemsSingleVendor(
                categoryId: $categoryId
                skip: $skip
                limit: $limit
                search: $search
              ) {
                categoryId
                categoryName
                items { id title image isOutOfStock }
                pagination { currentPage totalPages totalItems hasMore }
              }
            }
        """

        first_page = self.query(
            query,
            variables={
                "categoryId": str(self.category.pk),
                "skip": 0,
                "limit": 1,
            },
        )
        self.assertResponseNoErrors(first_page)
        first_result = first_page.json()["data"]["getCategoryItemsSingleVendor"]
        self.assertEqual(first_result["categoryName"], "Burgers")
        self.assertEqual(first_result["items"][0]["title"], "Classic Burger")
        self.assertEqual(first_result["pagination"]["totalItems"], 2)
        self.assertTrue(first_result["pagination"]["hasMore"])

        second_page = self.query(
            query,
            variables={
                "categoryId": str(self.category.pk),
                "skip": 1,
                "limit": 1,
            },
        )
        self.assertResponseNoErrors(second_page)
        second_result = second_page.json()["data"]["getCategoryItemsSingleVendor"]
        self.assertEqual(second_result["items"][0]["title"], "Veggie Burger")
        self.assertEqual(second_result["pagination"]["currentPage"], 2)
        self.assertEqual(second_result["pagination"]["totalPages"], 2)
        self.assertFalse(second_result["pagination"]["hasMore"])

        search_result = self.query(
            query,
            variables={
                "categoryId": str(self.category.pk),
                "skip": 0,
                "limit": 24,
                "search": "veggie",
            },
        )
        self.assertResponseNoErrors(search_result)
        search_items = search_result.json()["data"]["getCategoryItemsSingleVendor"][
            "items"
        ]
        self.assertEqual([item["title"] for item in search_items], ["Veggie Burger"])

    def test_public_configuration_returns_local_store_defaults(self):
        response = self.query(
            """
            query {
              configuration: publicConfiguration {
                _id currency currencySymbol deliveryRate
                twilioEnabled publishableKey appAmplitudeApiKey
                customerAppSentryUrl termsAndConditions privacyPolicy
                skipMobileVerification skipEmailVerification costType
              }
              shared: configuration {
                _id webClientID webAmplitudeApiKey googleMapLibraries
                googleColor webSentryUrl clientId firebaseKey authDomain
                projectId storageBucket msgSenderId appId
              }
            }
            """
        )

        self.assertResponseNoErrors(response)
        configuration = response.json()["data"]["configuration"]
        self.assertEqual(configuration["currency"], "USD")
        self.assertEqual(configuration["currencySymbol"], "$")
        self.assertEqual(configuration["deliveryRate"], 2.5)
        shared = response.json()["data"]["shared"]
        self.assertEqual(shared["_id"], configuration["_id"])
        self.assertEqual(shared["googleMapLibraries"], "places,drawing,geometry")


class MultiVendorDiscoveryTests(GraphQLTestCase):
    GRAPHQL_URL = "/graphql"

    @classmethod
    def setUpTestData(cls):
        cuisine = Cuisine.objects.create(
            name="Burgers",
            slug="burgers",
            description="Burgers and grills.",
            shop_type=Cuisine.ShopType.RESTAURANT,
        )
        cls.restaurant = Restaurant.objects.create(
            name="Enatega Grill",
            slug="enatega-grill",
            shop_type=Restaurant.ShopType.RESTAURANT,
            location={"coordinates": [-73.9, 40.7]},
            review_average="4.80",
            opening_times=[
                {
                    "day": "Monday",
                    "times": [
                        {"startTime": ["9", "00"], "endTime": ["21", "00"]}
                    ],
                }
            ],
        )
        cls.restaurant.cuisines.add(cuisine)
        ShopType.objects.create(name="Restaurants", slug="restaurant")
        cls.zone = DeliveryZone.objects.create(
            title="Central",
            description="Local delivery area.",
            location={
                "coordinates": [
                    [
                        [-1, -1],
                        [1, -1],
                        [1, 1],
                        [-1, 1],
                        [-1, -1],
                    ]
                ]
            },
        )
        Banner.objects.create(
            title="Welcome",
            slug="welcome",
            shop_type="restaurant",
            file="https://example.com/banner.png",
        )

    def test_multivendor_home_queries_return_restaurants_cuisines_and_shop_types(self):
        response = self.query(
            """
            query {
              banners { _id title slug shopType }
              attachedCuisines { _id name shopType }
              nearByRestaurantsCuisines(shopType: "restaurant") {
                _id name shopType
              }
              nearByRestaurantsPreview(
                latitude: 40.7, longitude: -73.9, page: 1, limit: 6
              ) {
                restaurants {
                  _id name shopType minimumOrder deliveryTime reviewAverage
                  location { coordinates }
                  cuisines
                  openingTimes { day times { startTime endTime } }
                  isAvailable isActive
                }
              }
              mostOrderedRestaurantsPreview(
                latitude: 40.7, longitude: -73.9, page: 1, limit: 6
              ) { _id name }
              topRatedVendorsPreview(latitude: 40.7, longitude: -73.9) {
                _id name reviewAverage
              }
              fetchAllShopTypes {
                data { _id image name slug }
              }
            }
            """
        )

        self.assertResponseNoErrors(response)
        data = response.json()["data"]
        self.assertEqual(data["banners"][0]["slug"], "welcome")
        self.assertEqual(data["attachedCuisines"][0]["name"], "Burgers")
        restaurant = data["nearByRestaurantsPreview"]["restaurants"][0]
        self.assertEqual(restaurant["name"], "Enatega Grill")
        self.assertEqual(restaurant["location"]["coordinates"], [-73.9, 40.7])
        self.assertEqual(restaurant["openingTimes"][0]["day"], "Monday")
        self.assertEqual(
            data["nearByRestaurantsCuisines"][0]["shopType"], "restaurant"
        )
        self.assertEqual(data["fetchAllShopTypes"]["data"][0]["slug"], "restaurant")

    def test_zones_query_returns_delivery_zone_geometry(self):
        response = self.query(
            """
            query {
              zones {
                _id title description isActive
                location { coordinates }
              }
            }
            """
        )

        self.assertResponseNoErrors(response)
        zones = response.json()["data"]["zones"]
        self.assertEqual(len(zones), 1)
        self.assertEqual(zones[0]["_id"], str(self.zone.pk))
        self.assertTrue(zones[0]["isActive"])
        self.assertEqual(
            zones[0]["location"]["coordinates"],
            self.zone.location["coordinates"],
        )
