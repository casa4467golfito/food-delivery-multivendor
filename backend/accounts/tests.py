from unittest.mock import ANY, patch

from django.contrib.auth.hashers import is_password_usable
from django.core.management import call_command
from django.test import override_settings
from graphene_django.utils.testing import GraphQLTestCase

from catalog.models import StoreConfiguration
from .models import DemoAccount


class DemoAuthenticationTests(GraphQLTestCase):
    GRAPHQL_URL = "/graphql"

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        with override_settings(DEBUG=True):
            call_command("seed_demo_users")

    def test_seeded_demo_credentials_authenticate(self):
        cases = (
            (
                "mutation { ownerLogin(email: \"admin@fastfresh.com\", password: \"Admin@12345\") { userId token tokenExpiration refreshToken refreshTokenExpiration email userType restaurants { _id orderId name image address } permissions userTypeId image name } }",
                "ownerLogin",
            ),
            (
                "mutation { ownerLogin(email: \"admin@multivendor.local\", password: \"Admin@12345\") { userId token tokenExpiration refreshToken refreshTokenExpiration email userType restaurants { _id orderId name image address } permissions userTypeId image name } }",
                "ownerLogin",
            ),
            (
                "mutation { login(email: \"customer@fresh.com\", password: \"Customer@12345\", type: \"default\") { userId token email isActive } }",
                "login",
            ),
            (
                "mutation { login(email: \"demo-customer@enatega.com\", password: \"123123\", type: \"default\") { userId token email isActive } }",
                "login",
            ),
            (
                "mutation { restaurantLogin(username: \"FalafelTmeer@yopmail.com\", password: \"Yalla0014yalla0014@\") { token restaurantId } }",
                "restaurantLogin",
            ),
            (
                "mutation { restaurantLogin(username: \"store@fastfresh.local\", password: \"Store@12345\") { token restaurantId } }",
                "restaurantLogin",
            ),
            (
                "mutation { riderLogin(username: \"ryanabotreef\", password: \"Rider@123\", timeZone: \"UTC\") { token userId } }",
                "riderLogin",
            ),
            (
                "mutation { riderLogin(username: \"enategaRider@gmail.com\", password: \"Enatega@123\", timeZone: \"UTC\") { token userId } }",
                "riderLogin",
            ),
        )

        for query, field in cases:
            with self.subTest(field=field, query=query):
                response = self.query(query)
                self.assertResponseNoErrors(response)
                result = response.json()["data"][field]
                self.assertTrue(result["token"])
                self.assertTrue(result.get("userId") or result.get("restaurantId"))

    def test_admin_login_preflight_allows_frontend_platform_header(self):
        with override_settings(CORS_ALLOW_ALL_ORIGINS=True):
            response = self.client.options(
                self.GRAPHQL_URL,
                HTTP_ORIGIN="http://localhost:3001",
                HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
                HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type,x-platform,nonce",
            )

        self.assertEqual(response.status_code, 200)
        self.assertIn(
            "x-platform", response["Access-Control-Allow-Headers"].lower()
        )

    def test_admin_session_requires_and_accepts_login_token(self):
        login = self.query(
            'mutation { ownerLogin(email: "admin@fastfresh.com", password: "Admin@12345") { token } }'
        ).json()["data"]["ownerLogin"]
        response = self.query(
            "{ ownerSession { userId email userType isActive } }",
            headers={"Authorization": f"Bearer {login['token']}"},
        )
        self.assertResponseNoErrors(response)
        self.assertEqual(response.json()["data"]["ownerSession"]["userType"], "ADMIN")

    def test_invalid_password_is_rejected(self):
        response = self.query(
            'mutation { login(email: "customer@fresh.com", password: "wrong", type: "default") { token } }'
        )
        self.assertIn("errors", response.json())

    def test_customer_login_and_profile_match_web_contract(self):
        response = self.query(
            """
            mutation Login(
              $type: String!, $email: String, $password: String,
              $appleId: String, $idToken: String, $name: String,
              $notificationToken: String, $isActive: Boolean
            ) {
              login(
                type: $type, email: $email, password: $password,
                appleId: $appleId, idToken: $idToken, name: $name,
                notificationToken: $notificationToken, isActive: $isActive
              ) {
                userId token tokenExpiration name phone phoneIsVerified
                email emailIsVerified picture isNewUser userTypeId isActive
                addresses {
                  location { coordinates }
                  deliveryAddress
                }
              }
            }
            """,
            variables={
                "type": "default",
                "email": "demo-customer@enatega.com",
                "password": "123123",
            },
        )

        self.assertResponseNoErrors(response)
        login = response.json()["data"]["login"]
        self.assertTrue(login["token"])
        self.assertEqual(login["email"], "demo-customer@enatega.com")
        self.assertTrue(login["emailIsVerified"])
        self.assertTrue(login["phoneIsVerified"])
        self.assertEqual(login["addresses"], [])

        profile_response = self.query(
            """
            query {
              profile {
                _id name phone phoneIsVerified email emailIsVerified
                notificationToken isOrderNotification isOfferNotification
                addresses {
                  _id label deliveryAddress details
                  location { coordinates }
                  selected
                }
                favourite
              }
            }
            """,
            headers={"Authorization": f"Bearer {login['token']}"},
        )

        self.assertResponseNoErrors(profile_response)
        profile = profile_response.json()["data"]["profile"]
        self.assertEqual(profile["_id"], login["userId"])
        self.assertEqual(profile["email"], "demo-customer@enatega.com")
        self.assertEqual(profile["addresses"], [])

    def test_create_user_registers_customer_and_checks_phone(self):
        response = self.query(
            """
            mutation CreateUser(
              $phone: String, $email: String, $password: String,
              $name: String, $notificationToken: String, $appleId: String,
              $emailIsVerified: Boolean, $phoneIsVerified: Boolean,
              $isPhoneExists: Boolean, $mode: String
            ) {
              createUser(userInput: {
                phone: $phone
                email: $email
                password: $password
                name: $name
                notificationToken: $notificationToken
                appleId: $appleId
                emailIsVerified: $emailIsVerified
                phoneIsVerified: $phoneIsVerified
                isPhoneExists: $isPhoneExists
                mode: $mode
              }) {
                userId token email emailIsVerified phone phoneIsVerified isNewUser
              }
            }
            """,
            variables={
                "email": "new-customer@example.com",
                "password": "Prueba.123456",
                "name": "New Customer",
                "phone": "+15551234567",
                "mode": "MULTI",
            },
        )

        self.assertResponseNoErrors(response)
        user = response.json()["data"]["createUser"]
        self.assertTrue(user["token"])
        self.assertTrue(user["emailIsVerified"])
        self.assertTrue(user["phoneIsVerified"])
        self.assertTrue(user["isNewUser"])
        account = DemoAccount.objects.get(pk=user["userId"])
        self.assertEqual(account.mode, DemoAccount.Mode.MULTI)
        self.assertNotEqual(account.password_hash, "Prueba.123456")

        phone_response = self.query(
            'mutation { phoneExist(phone: "+15551234567") { _id } }'
        )
        self.assertResponseNoErrors(phone_response)
        self.assertEqual(
            phone_response.json()["data"]["phoneExist"]["_id"], user["userId"]
        )

        login_response = self.query(
            'mutation { login(type: "default", email: "new-customer@example.com", password: "Prueba.123456") { userId token } }'
        )
        self.assertResponseNoErrors(login_response)
        self.assertEqual(
            login_response.json()["data"]["login"]["userId"], user["userId"]
        )

    def test_create_user_rejects_duplicate_email_and_weak_password(self):
        duplicate = self.query(
            """
            mutation {
              createUser(userInput: {
                email: "demo-customer@enatega.com"
                password: "Different@123"
                name: "Duplicate Customer"
                mode: "MULTI"
              }) {
                userId
              }
            }
            """
        )
        self.assertEqual(
            duplicate.json()["errors"][0]["extensions"]["code"], "ACCOUNT_EXISTS"
        )

        weak_password = self.query(
            """
            mutation {
              createUser(userInput: {
                email: "weak-password@example.com"
                password: "password"
                name: "Weak Password"
                mode: "MULTI"
              }) {
                userId
              }
            }
            """
        )
        self.assertEqual(
            weak_password.json()["errors"][0]["extensions"]["code"],
            "BAD_USER_INPUT",
        )

    @override_settings(GOOGLE_CLIENT_ID="test-client.apps.googleusercontent.com")
    @patch("accounts.schema.google_id_token.verify_oauth2_token")
    def test_google_login_verifies_token_and_creates_customer(self, verify_token):
        verify_token.return_value = {
            "sub": "google-user-123",
            "email": "Google.Customer@example.com",
            "email_verified": True,
            "name": "Google Customer",
            "picture": "https://example.com/avatar.png",
        }
        response = self.query(
            """
            mutation {
              login(
                type: "google"
                idToken: "signed-google-token"
              ) {
                userId token email emailIsVerified phoneIsVerified
                name picture isNewUser
              }
            }
            """,
            headers={"X-App-Mode": "SINGLE"},
        )

        self.assertResponseNoErrors(response)
        result = response.json()["data"]["login"]
        account = DemoAccount.objects.get(pk=result["userId"])
        verify_token.assert_called_once_with(
            "signed-google-token",
            ANY,
            "test-client.apps.googleusercontent.com",
        )
        self.assertEqual(account.identifier, "google.customer@example.com")
        self.assertEqual(account.mode, DemoAccount.Mode.SINGLE)
        self.assertTrue(account.email_is_verified)
        self.assertFalse(is_password_usable(account.password_hash))
        self.assertTrue(result["isNewUser"])
        self.assertTrue(result["token"])

    @override_settings(GOOGLE_CLIENT_ID="test-client.apps.googleusercontent.com")
    @patch("accounts.schema.google_id_token.verify_oauth2_token")
    def test_google_login_rejects_unverified_email(self, verify_token):
        verify_token.return_value = {
            "sub": "google-user-unverified",
            "email": "unverified@example.com",
            "email_verified": False,
        }
        response = self.query(
            """
            mutation {
              login(type: "google", idToken: "signed-google-token") {
                userId
              }
            }
            """
        )

        self.assertEqual(
            response.json()["errors"][0]["extensions"]["code"], "UNAUTHENTICATED"
        )
        self.assertFalse(
            DemoAccount.objects.filter(
                identifier="unverified@example.com"
            ).exists()
        )

    @override_settings(GOOGLE_CLIENT_ID="")
    def test_google_login_reports_missing_server_configuration(self):
        StoreConfiguration.objects.all().delete()
        response = self.query(
            """
            mutation {
              login(type: "google", idToken: "signed-google-token") {
                userId
              }
            }
            """
        )

        self.assertEqual(
            response.json()["errors"][0]["extensions"]["code"],
            "SOCIAL_LOGIN_NOT_CONFIGURED",
        )

    def test_email_exist_only_reports_seeded_customers(self):
        response = self.query(
            'mutation { emailExist(email: "demo-customer@enatega.com") { _id } }'
        )
        self.assertResponseNoErrors(response)
        self.assertTrue(response.json()["data"]["emailExist"]["_id"])

    def test_profile_requires_a_valid_customer_token(self):
        response = self.query("query { profile { _id email } }")

        self.assertIn("errors", response.json())
        self.assertEqual(
            response.json()["errors"][0]["extensions"]["code"], "UNAUTHENTICATED"
        )

    @override_settings(GOOGLE_CLIENT_ID="test-client.apps.googleusercontent.com")
    def test_public_configuration_exposes_google_client_id(self):
        response = self.query("{ configuration { webClientID } }")

        self.assertResponseNoErrors(response)
        self.assertEqual(
            response.json()["data"]["configuration"]["webClientID"],
            "test-client.apps.googleusercontent.com",
        )
