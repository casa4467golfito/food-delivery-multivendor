from datetime import timedelta
import re

import graphene
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleAuthRequest
from google.oauth2 import id_token as google_id_token
from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core import signing
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db import IntegrityError, transaction
from django.utils import timezone
from graphql import GraphQLError

from catalog.models import StoreConfiguration
from catalog.schema import CatalogQuery

from .models import DemoAccount

ACCESS_TOKEN_SALT = "enatega.local.access"
REFRESH_TOKEN_SALT = "enatega.local.refresh"
PUBLIC_TOKEN_SALT = "enatega.local.public"


class RestaurantType(graphene.ObjectType):
    id = graphene.ID(name="_id")
    order_id = graphene.String(name="orderId")
    name = graphene.String()
    image = graphene.String()
    address = graphene.String()


class LoginPayload(graphene.ObjectType):
    user_id = graphene.ID(name="userId")
    token = graphene.String()
    token_expiration = graphene.DateTime(name="tokenExpiration")
    refresh_token = graphene.String(name="refreshToken")
    refresh_token_expiration = graphene.DateTime(name="refreshTokenExpiration")
    email = graphene.String()
    email_is_verified = graphene.Boolean(name="emailIsVerified")
    phone_is_verified = graphene.Boolean(name="phoneIsVerified")
    user_type = graphene.String(name="userType")
    user_type_id = graphene.ID(name="userTypeId")
    permissions = graphene.List(graphene.String)
    restaurants = graphene.List(RestaurantType)
    image = graphene.String()
    picture = graphene.String()
    name = graphene.String()
    phone = graphene.String()
    addresses = graphene.List(lambda: CustomerAddressType)
    is_active = graphene.Boolean(name="isActive")
    is_new_user = graphene.Boolean(name="isNewUser")


class CustomerAddressLocationType(graphene.ObjectType):
    coordinates = graphene.List(graphene.Float)


class CustomerAddressType(graphene.ObjectType):
    location = graphene.Field(CustomerAddressLocationType)
    delivery_address = graphene.String(name="deliveryAddress")


class CustomerProfileAddressType(CustomerAddressType):
    id = graphene.ID(name="_id")
    label = graphene.String()
    details = graphene.String()
    selected = graphene.Boolean()


class CustomerProfileType(graphene.ObjectType):
    id = graphene.ID(name="_id")
    name = graphene.String()
    phone = graphene.String()
    phone_is_verified = graphene.Boolean(name="phoneIsVerified")
    email = graphene.String()
    email_is_verified = graphene.Boolean(name="emailIsVerified")
    notification_token = graphene.String(name="notificationToken")
    is_order_notification = graphene.Boolean(name="isOrderNotification")
    is_offer_notification = graphene.Boolean(name="isOfferNotification")
    addresses = graphene.List(CustomerProfileAddressType)
    favourite = graphene.List(graphene.ID)


class StoreLoginPayload(graphene.ObjectType):
    token = graphene.String()
    restaurant_id = graphene.ID(name="restaurantId")


class RiderLoginPayload(graphene.ObjectType):
    token = graphene.String()
    user_id = graphene.ID(name="userId")


class EmailExistPayload(graphene.ObjectType):
    id = graphene.ID(name="_id")


class MetricsPayload(graphene.ObjectType):
    excellence = graphene.String()
    topgun = graphene.String()
    experience = graphene.String()
    skydiver = graphene.String()
    rider = graphene.String()
    haha = graphene.String()
    hehe = graphene.DateTime()
    huhu = graphene.String()
    yoyo = graphene.String()
    turu = graphene.String()


def _tokens(account):
    now = timezone.now()
    token_expiration = now + timedelta(seconds=settings.ACCESS_TOKEN_MAX_AGE)
    refresh_expiration = now + timedelta(seconds=settings.REFRESH_TOKEN_MAX_AGE)
    token = signing.dumps(str(account.pk), salt=ACCESS_TOKEN_SALT)
    refresh_token = signing.dumps(str(account.pk), salt=REFRESH_TOKEN_SALT)
    return token, token_expiration, refresh_token, refresh_expiration


def _login_payload(account):
    token, token_expiration, refresh_token, refresh_expiration = _tokens(account)
    return {
        "user_id": str(account.pk),
        "token": token,
        "token_expiration": token_expiration,
        "refresh_token": refresh_token,
        "refresh_token_expiration": refresh_expiration,
        "email": account.identifier if "@" in account.identifier else "",
        "email_is_verified": account.email_is_verified,
        "phone_is_verified": account.phone_is_verified,
        "user_type": "ADMIN" if account.role == DemoAccount.Role.ADMIN else account.role,
        "user_type_id": str(account.restaurant_id)
        if account.role == DemoAccount.Role.STORE
        else None,
        "permissions": [],
        "restaurants": [],
        "image": account.picture,
        "picture": account.picture,
        "name": account.name,
        "phone": account.phone,
        "addresses": [],
        "is_active": account.is_active,
        "is_new_user": False,
    }


def _authenticate(identifier, password, role):
    if not identifier or not password:
        raise GraphQLError(
            "Invalid credentials", extensions={"code": "UNAUTHENTICATED"}
        )
    account = (
        DemoAccount.objects.filter(
            identifier__iexact=identifier.strip(),
            role=role,
            is_active=True,
        )
        .first()
    )
    if account is None or not check_password(password, account.password_hash):
        raise GraphQLError(
            "Invalid credentials", extensions={"code": "UNAUTHENTICATED"}
        )
    return account


def _google_login(id_token, mode, notification_token):
    client_id = settings.GOOGLE_CLIENT_ID or (
        StoreConfiguration.objects.filter(pk=1)
        .values_list("web_client_id", flat=True)
        .first()
        or ""
    )
    if not client_id:
        raise GraphQLError(
            "Google login is not configured. Set GOOGLE_CLIENT_ID in backend/.env.",
            extensions={"code": "SOCIAL_LOGIN_NOT_CONFIGURED"},
        )
    if not id_token:
        raise GraphQLError(
            "A Google identity token is required.",
            extensions={"code": "BAD_USER_INPUT"},
        )

    mode = (mode or DemoAccount.Mode.MULTI).upper()
    if mode not in DemoAccount.Mode.values:
        raise GraphQLError(
            "Unsupported account mode.", extensions={"code": "BAD_USER_INPUT"}
        )

    try:
        claims = google_id_token.verify_oauth2_token(
            id_token, GoogleAuthRequest(), client_id
        )
    except (GoogleAuthError, ValueError) as error:
        raise GraphQLError(
            "Invalid or expired Google identity token.",
            extensions={"code": "UNAUTHENTICATED"},
        ) from error

    email = (claims.get("email") or "").strip().lower()
    email_verified = claims.get("email_verified") in (True, "true")
    if not claims.get("sub") or not email or not email_verified:
        raise GraphQLError(
            "Google must provide a verified email address.",
            extensions={"code": "UNAUTHENTICATED"},
        )

    configuration = StoreConfiguration.objects.filter(pk=1).first()
    if configuration is None:
        configuration = StoreConfiguration()
    google_name = (claims.get("name") or "").strip()[:120]
    google_picture = claims.get("picture") or ""
    if not google_picture.startswith("https://") or len(google_picture) > 200:
        google_picture = ""

    try:
        with transaction.atomic():
            account = DemoAccount.objects.filter(identifier__iexact=email).first()
            is_new_user = account is None
            if account is not None:
                if account.role != DemoAccount.Role.CUSTOMER or not account.is_active:
                    raise GraphQLError(
                        "This email cannot be used for customer sign-in.",
                        extensions={"code": "ACCOUNT_EXISTS"},
                    )
                update_fields = []
                if not account.email_is_verified:
                    account.email_is_verified = True
                    update_fields.append("email_is_verified")
                if not account.name and google_name:
                    account.name = google_name
                    update_fields.append("name")
                if not account.picture and google_picture:
                    account.picture = google_picture
                    update_fields.append("picture")
                if notification_token and not account.notification_token:
                    account.notification_token = notification_token
                    update_fields.append("notification_token")
                if update_fields:
                    account.save(update_fields=update_fields)
            else:
                account = DemoAccount.objects.create(
                    identifier=email,
                    role=DemoAccount.Role.CUSTOMER,
                    mode=mode,
                    password_hash=make_password(None),
                    name=google_name or email.split("@", 1)[0],
                    notification_token=notification_token or "",
                    email_is_verified=True,
                    phone_is_verified=configuration.skip_mobile_verification,
                    picture=google_picture,
                )
    except IntegrityError as error:
        account = DemoAccount.objects.filter(identifier__iexact=email).first()
        if (
            account is None
            or account.role != DemoAccount.Role.CUSTOMER
            or not account.is_active
        ):
            raise GraphQLError(
                "This email cannot be used for customer sign-in.",
                extensions={"code": "ACCOUNT_EXISTS"},
            ) from error
        is_new_user = False

    payload = _login_payload(account)
    payload["is_new_user"] = is_new_user
    return payload


def _account_from_request(request):
    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    try:
        account_id = signing.loads(
            token,
            salt=ACCESS_TOKEN_SALT,
            max_age=settings.ACCESS_TOKEN_MAX_AGE,
        )
    except signing.BadSignature:
        return None
    try:
        return DemoAccount.objects.get(pk=account_id, is_active=True)
    except (DemoAccount.DoesNotExist, ValueError):
        return None


class Query(CatalogQuery, graphene.ObjectType):
    owner_session = graphene.Field(LoginPayload)
    profile = graphene.Field(CustomerProfileType)

    @staticmethod
    def resolve_owner_session(_root, info):
        account = _account_from_request(info.context)
        if not account or account.role != DemoAccount.Role.ADMIN:
            raise GraphQLError(
                "Authentication required", extensions={"code": "UNAUTHENTICATED"}
            )
        return _login_payload(account)

    @staticmethod
    def resolve_profile(_root, info):
        account = _account_from_request(info.context)
        if not account or account.role != DemoAccount.Role.CUSTOMER:
            raise GraphQLError(
                "Authentication required", extensions={"code": "UNAUTHENTICATED"}
            )
        return {
            "id": str(account.pk),
            "name": account.name,
            "phone": account.phone,
            "phone_is_verified": account.phone_is_verified,
            "email": account.identifier if "@" in account.identifier else "",
            "email_is_verified": account.email_is_verified,
            "notification_token": account.notification_token,
            "is_order_notification": account.is_order_notification,
            "is_offer_notification": account.is_offer_notification,
            "addresses": [],
            "favourite": [],
        }


class OwnerLogin(graphene.Mutation):
    class Arguments:
        email = graphene.String(required=True)
        password = graphene.String(required=True)

    Output = LoginPayload

    @staticmethod
    def mutate(_root, _info, email, password):
        return _login_payload(
            _authenticate(email, password, DemoAccount.Role.ADMIN)
        )


class CustomerLogin(graphene.Mutation):
    class Arguments:
        email = graphene.String()
        password = graphene.String()
        type = graphene.String(required=True)
        apple_id = graphene.String(name="appleId")
        id_token = graphene.String(name="idToken")
        name = graphene.String()
        notification_token = graphene.String(name="notificationToken")
        is_active = graphene.Boolean(name="isActive")

    Output = LoginPayload

    @staticmethod
    def mutate(
        _root,
        _info,
        email=None,
        password=None,
        type="default",
        id_token=None,
        notification_token=None,
        **_kwargs,
    ):
        if type.lower() == "google":
            mode = _info.context.headers.get(
                "X-App-Mode", DemoAccount.Mode.MULTI
            ).upper()
            return _google_login(id_token, mode, notification_token)
        if type.lower() not in ("default", "email", "password"):
            raise GraphQLError(
                "This social login provider is not supported.",
                extensions={"code": "SOCIAL_LOGIN_NOT_CONFIGURED"},
            )
        return _login_payload(
            _authenticate(email, password, DemoAccount.Role.CUSTOMER)
        )


class CreateUserInput(graphene.InputObjectType):
    phone = graphene.String()
    email = graphene.String()
    password = graphene.String()
    name = graphene.String()
    notification_token = graphene.String(name="notificationToken")
    apple_id = graphene.String(name="appleId")
    email_is_verified = graphene.Boolean(name="emailIsVerified")
    phone_is_verified = graphene.Boolean(name="phoneIsVerified")
    is_phone_exists = graphene.Boolean(name="isPhoneExists")
    mode = graphene.String()


class CreateUser(graphene.Mutation):
    class Arguments:
        user_input = CreateUserInput(required=True, name="userInput")

    Output = LoginPayload

    @staticmethod
    def mutate(_root, _info, user_input):
        email = (user_input.email or "").strip().lower()
        password = user_input.password or ""
        name = (user_input.name or "").strip()
        phone = (user_input.phone or "").strip()
        mode = (user_input.mode or DemoAccount.Mode.MULTI).upper()

        if not email or not password or not name:
            raise GraphQLError(
                "Name, email, and password are required.",
                extensions={"code": "BAD_USER_INPUT"},
            )
        try:
            validate_email(email)
        except ValidationError as error:
            raise GraphQLError(
                "Enter a valid email address.",
                extensions={"code": "BAD_USER_INPUT"},
            ) from error
        if not re.fullmatch(
            r"(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[.@$!%*?&])[A-Za-z\d.@$!%*?&]{6,}",
            password,
        ):
            raise GraphQLError(
                "Password must contain uppercase, lowercase, a number, a special character, and at least 6 characters.",
                extensions={"code": "BAD_USER_INPUT"},
            )
        if mode not in DemoAccount.Mode.values:
            raise GraphQLError(
                "Unsupported account mode.", extensions={"code": "BAD_USER_INPUT"}
            )

        configuration = StoreConfiguration.objects.filter(pk=1).first()
        if configuration is None:
            configuration = StoreConfiguration()
        email_is_verified = bool(
            user_input.email_is_verified or configuration.skip_email_verification
        )
        phone_is_verified = bool(
            user_input.phone_is_verified or configuration.skip_mobile_verification
        )

        try:
            with transaction.atomic():
                account = DemoAccount.objects.filter(
                    identifier__iexact=email
                ).first()
                is_new_user = account is None
                phone_owner = (
                    DemoAccount.objects.filter(
                        phone=phone,
                        role=DemoAccount.Role.CUSTOMER,
                        is_active=True,
                    )
                    .exclude(pk=account.pk if account else None)
                    .first()
                    if phone
                    else None
                )
                if phone_owner and not user_input.is_phone_exists:
                    raise GraphQLError(
                        "Phone number is already registered.",
                        extensions={"code": "PHONE_EXISTS"},
                    )
                if account is None:
                    account = DemoAccount.objects.create(
                        identifier=email,
                        role=DemoAccount.Role.CUSTOMER,
                        mode=mode,
                        password_hash=make_password(password),
                        name=name,
                        phone=phone,
                        notification_token=user_input.notification_token or "",
                        email_is_verified=email_is_verified,
                        phone_is_verified=phone_is_verified,
                    )
                else:
                    if (
                        account.role != DemoAccount.Role.CUSTOMER
                        or not account.is_active
                        or not check_password(password, account.password_hash)
                    ):
                        raise GraphQLError(
                            "Email is already registered.",
                            extensions={"code": "ACCOUNT_EXISTS"},
                        )
                    account.name = name
                    account.phone = phone or account.phone
                    account.notification_token = (
                        user_input.notification_token or account.notification_token
                    )
                    account.email_is_verified = (
                        account.email_is_verified or email_is_verified
                    )
                    account.phone_is_verified = (
                        account.phone_is_verified or phone_is_verified
                    )
                    account.save(
                        update_fields=[
                            "name",
                            "phone",
                            "notification_token",
                            "email_is_verified",
                            "phone_is_verified",
                        ]
                    )
        except IntegrityError as error:
            raise GraphQLError(
                "Email is already registered.",
                extensions={"code": "ACCOUNT_EXISTS"},
            ) from error

        payload = _login_payload(account)
        payload["is_new_user"] = is_new_user
        return payload


class RestaurantLogin(graphene.Mutation):
    class Arguments:
        username = graphene.String(required=True)
        password = graphene.String(required=True)
        notification_token = graphene.String(name="notificationToken")

    Output = StoreLoginPayload

    @staticmethod
    def mutate(_root, _info, username, password, **_kwargs):
        account = _authenticate(username, password, DemoAccount.Role.STORE)
        token, _, _, _ = _tokens(account)
        return {"token": token, "restaurant_id": str(account.restaurant_id)}


class RiderLogin(graphene.Mutation):
    class Arguments:
        username = graphene.String()
        password = graphene.String()
        notification_token = graphene.String(name="notificationToken")
        time_zone = graphene.String(required=True, name="timeZone")

    Output = RiderLoginPayload

    @staticmethod
    def mutate(_root, _info, username=None, password=None, **_kwargs):
        account = _authenticate(username, password, DemoAccount.Role.RIDER)
        token, _, _, _ = _tokens(account)
        return {"token": token, "user_id": str(account.pk)}


class EmailExist(graphene.Mutation):
    class Arguments:
        email = graphene.String(required=True)

    Output = EmailExistPayload

    @staticmethod
    def mutate(_root, _info, email):
        account = DemoAccount.objects.filter(
            identifier__iexact=email.strip(),
            role=DemoAccount.Role.CUSTOMER,
            is_active=True,
        ).first()
        return {"id": str(account.pk)} if account else None


class PhoneExist(graphene.Mutation):
    class Arguments:
        phone = graphene.String(required=True)

    Output = EmailExistPayload

    @staticmethod
    def mutate(_root, _info, phone):
        account = DemoAccount.objects.filter(
            phone=phone.strip(),
            role=DemoAccount.Role.CUSTOMER,
            is_active=True,
        ).first()
        return {"id": str(account.pk)} if account else None


class MetricsGeneral(graphene.Mutation):
    Output = MetricsPayload

    @staticmethod
    def mutate(_root, _info):
        expires_at = timezone.now() + timedelta(minutes=30)
        token = signing.dumps(
            {"public": True}, salt=PUBLIC_TOKEN_SALT
        )
        return {
            "excellence": token,
            "topgun": token,
            "experience": token,
            "skydiver": token,
            "rider": token,
            "haha": token,
            "hehe": expires_at,
            "huhu": token,
            "yoyo": token,
            "turu": token,
        }


class Mutation(graphene.ObjectType):
    owner_login = OwnerLogin.Field()
    login = CustomerLogin.Field()
    create_user = CreateUser.Field()
    restaurant_login = RestaurantLogin.Field()
    rider_login = RiderLogin.Field()
    email_exist = EmailExist.Field()
    phone_exist = PhoneExist.Field()
    metrics_general = MetricsGeneral.Field()


schema = graphene.Schema(query=Query, mutation=Mutation)
