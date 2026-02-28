from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from django.shortcuts import redirect

import requests
import json
import urllib.parse
import logging

from urllib.parse import urlencode


logger = logging.getLogger(__name__)
User = get_user_model()


# ============================
# CONFIG HELPERS
# ============================

def get_google_client():
    client_id = getattr(settings, "GOOGLE_CLIENT_ID", None)
    client_secret = getattr(settings, "GOOGLE_CLIENT_SECRET", None)

    if not client_id or not client_secret:
        raise RuntimeError(
            "GOOGLE_CLIENT_ID o GOOGLE_CLIENT_SECRET no definidos"
        )

    return client_id, client_secret


def get_redirect_uri():
    return getattr(
        settings,
        "OAUTH_REDIRECT_URI",
        "http://127.0.0.1:8000/api/auth/google/callback/"
    )


# ============================
# REDIRECT A GOOGLE
# ============================

@api_view(["GET"])
@permission_classes([AllowAny])
def google_oauth_redirect(request):

    client_id, _ = get_google_client()

    redirect_uri = get_redirect_uri()

    scopes = [
        "openid",
        "email",
        "profile"
    ]

    params = {

        "client_id": client_id,

        "redirect_uri": redirect_uri,

        "response_type": "code",

        "scope": " ".join(scopes),

        "access_type": "offline",

        "prompt": "consent"

    }

    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        + urlencode(params)
    )

    return redirect(auth_url)


# ============================
# CALLBACK DE GOOGLE
# ============================

@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def google_oauth_callback(request):

    code = request.data.get("code") or request.query_params.get("code")

    if not code:

        error = "No se recibió code"

        return redirect(
            f"/oauth/login/?error={urllib.parse.quote(error)}"
        )

    try:

        client_id, client_secret = get_google_client()

        redirect_uri = get_redirect_uri()


        # ============================
        # INTERCAMBIAR CODE POR TOKEN
        # ============================

        token_url = "https://oauth2.googleapis.com/token"

        token_data = {

            "code": code,

            "client_id": client_id,

            "client_secret": client_secret,

            "redirect_uri": redirect_uri,

            "grant_type": "authorization_code"

        }

        token_response = requests.post(

            token_url,

            data=token_data,

            timeout=10

        )

        token_response.raise_for_status()

        token_json = token_response.json()

        google_access_token = token_json.get("access_token")


        if not google_access_token:

            error = "Google no devolvió access_token"

            return redirect(
                f"/oauth/login/?error={urllib.parse.quote(error)}"
            )


        # ============================
        # OBTENER INFO USUARIO
        # ============================

        userinfo_url = (
            "https://www.googleapis.com/oauth2/v2/userinfo"
        )

        headers = {
            "Authorization": f"Bearer {google_access_token}"
        }

        userinfo_response = requests.get(

            userinfo_url,

            headers=headers,

            timeout=10

        )

        userinfo_response.raise_for_status()

        user_data = userinfo_response.json()


        email = user_data.get("email")

        if not email:

            error = "Google no devolvió email"

            return redirect(
                f"/oauth/login/?error={urllib.parse.quote(error)}"
            )


        # ============================
        # CREAR O ACTUALIZAR USUARIO
        # ============================

        user, created = User.objects.get_or_create(

            email=email,

            defaults={

                "username": email.split("@")[0],

                "first_name": user_data.get("given_name", ""),

                "last_name": user_data.get("family_name", ""),

            }

        )


        if not created:

            user.first_name = user_data.get(
                "given_name",
                user.first_name
            )

            user.last_name = user_data.get(
                "family_name",
                user.last_name
            )

            user.save()


        # ============================
        # GENERAR JWT
        # ============================

        refresh = RefreshToken.for_user(user)

        access = str(refresh.access_token)


        # ============================
        # PREPARAR RESPUESTA
        # ============================

        user_info = {

            "id": user.id,

            "email": user.email,

            "username": user.username,

            "first_name": user.first_name,

            "last_name": user.last_name

        }


        google_info = {

            "picture": user_data.get("picture"),

            "verified_email": user_data.get("verified_email")

        }


        redirect_url = (

            "/oauth/login/?"

            f"access_token={access}&"

            f"refresh_token={str(refresh)}&"

            f"user_info={urllib.parse.quote(json.dumps(user_info))}&"

            f"google_info={urllib.parse.quote(json.dumps(google_info))}&"

            f"message={urllib.parse.quote('Login exitoso con Google')}"

        )


        return redirect(redirect_url)


    except Exception as e:

        logger.error(str(e))

        return redirect(
            f"/oauth/login/?error={urllib.parse.quote(str(e))}"
        )