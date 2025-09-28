import uuid
from fastapi import APIRouter, HTTPException, status
from src.auth.dependencies import refresh_token_bearer_dependency, access_token_bearer_dependency, get_current_user_dependency, role_checker_dependency
from src.db.models import User
from src.db.main import get_session_dependency
from .service import UserService
from .utils import verify_password, create_access_token, Role, create_url_safe_token, decode_url_safe_token, generate_hash_password
from datetime import datetime, timedelta
from src.auth.schemas import PasswordResetConfirmModel, PasswordResetRequestModel, UserBooksModel, UserCreateSchema, UserUpdateSchema, AuthLoginSchema, UsersResponseSchema, EmailModel
from fastapi.responses import JSONResponse
from src.db.redis import add_jti_to_blocklist
from src.errors import UserAlreadyExists, InvalidCredentials, UserNotFound, InvalidToken, InvalidUUIDFormat, PasswordMismatch
from src.mail import mail, create_message
# from src.celery_tasks import send_email  # Temporarily commented out due to celery dependency
from src.config import Config

user_router = APIRouter()
auth_router = APIRouter()
user_service = UserService()

admin_role_checker = role_checker_dependency([Role.ADMIN.value])

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=User)
async def create_user(user_data: UserCreateSchema, session: get_session_dependency) -> User:
    user_email = await user_service.get_user_by_email(session, user_data.email)
    if user_email:
        raise UserAlreadyExists()
    new_user = await user_service.create_user(session, user_data)
    token = create_url_safe_token({"email": new_user.email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/verify/{token}"
    
    html_message = f"""
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background-color: #f4f6f8;
            color: #222;
            margin: 0;
            padding: 0;
        }}
        .container {{
            background: #fff;
            border-radius: 10px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.07);
            padding: 32px;
            max-width: 500px;
            margin: 40px auto;
        }}
        h1 {{
            color: #4F8A8B;
            font-size: 2em;
            margin-bottom: 18px;
        }}
        p {{
            font-size: 16px;
            line-height: 1.7;
        }}
        .verify-btn {{
            display: inline-block;
            background: #4F8A8B;
            color: #fff;
            padding: 12px 28px;
            border-radius: 6px;
            text-decoration: none;
            font-weight: 600;
            margin-top: 18px;
            border: 2px solid #357a7b;
            transition: background 0.2s, color 0.2s, border 0.2s;
        }}
        .verify-btn:hover {{
            background: #357a7b;
            color: #fff;
            border: 2px solid #4F8A8B;
        }}
        .note {{
            margin-top: 16px;
            font-size: 14px;
            color: #d9534f;
            background: #fff3cd;
            border-left: 4px solid #ffeeba;
            padding: 10px 16px;
            border-radius: 6px;
        }}
        @media (max-width: 600px) {{
            .container {{
                padding: 16px;
                max-width: 98vw;
            }}
            h1 {{
                font-size: 1.4em;
            }}
            p {{
                font-size: 15px;
            }}
        }}
    </style>
    <div class="container">
        <h1>Welcome to the App!</h1>
        <p>Hi {new_user.username} ({new_user.email}),</p>
        <p>Thank you for signing up. We're excited to have you join our community!</p>
        <p>To get started, please verify your email address by clicking the button below:</p>
        <a href="{link}" class="verify-btn">Verify Email</a>
        <div class="note">
            <strong>Note:</strong> The verification link is valid only for 1 hour.
        </div>
        <p>If you did not sign up for this account, please ignore this email.</p>
        <p>Best regards,<br>The Bookly Team</p>
    </div>
    """

    message = create_message(
        recipients=[new_user.email], subject="Verify your email", body=html_message
    )

    await mail.send_message(message)

    return {
        "message": "Account Created! Check email to verify your account",
        "user": new_user,
    }
    
@auth_router.get("/verify/{token}")
async def verify_user_account(token: str, session: get_session_dependency) -> JSONResponse:

    token_data = decode_url_safe_token(token)

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(session, user_email)

        if not user:
            raise UserNotFound()

        update_data = UserUpdateSchema(is_verified=True)
        await user_service.update_user(session, user, update_data)
        
        return JSONResponse(
            content={"message": "Account verified successfully"},
            status_code=status.HTTP_200_OK,
        )

    return JSONResponse(
        content={"message": "Error occured during verification"},
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )

@auth_router.post("/login")
async def login_user(auth_data: AuthLoginSchema, session: get_session_dependency) -> JSONResponse:
    user = await user_service.get_user_by_email(session, auth_data.email)
    
    if user and verify_password(auth_data.password, user.password_hash):
        access_token = create_access_token(user_data={"user_id": str(user.uid), "email": user.email})
        refresh_token = create_access_token(user_data={"user_id": str(user.uid), "email": user.email}, expiry=timedelta(days=7), refresh=True)
        
        return JSONResponse(
                content={
                    "message": "Login successful",
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "user": {"email": user.email, "uid": str(user.uid)},
                }
            )
    
    raise InvalidCredentials()

@auth_router.get('/logout')
async def revoke_token(token_details: dict = access_token_bearer_dependency) -> JSONResponse:
    jti = token_details['jti']

    await add_jti_to_blocklist(jti)

    return JSONResponse(
        content={
            "message":"Logged Out Successfully"
        },
        status_code=status.HTTP_200_OK
    )

@auth_router.get("/refresh_token")
async def get_new_access_token(token_details: dict = refresh_token_bearer_dependency) -> JSONResponse:
    expiry_timestamp = token_details["exp"]

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(user_data=token_details["user"])

        return JSONResponse(content={"access_token": new_access_token})

    raise InvalidToken()

@auth_router.get("/me", response_model=UserBooksModel)
async def get_current_user(user=get_current_user_dependency) -> UserBooksModel:
    return user


@auth_router.post("/send_mail")
async def send_mail(emails: EmailModel, current_user: dict = get_current_user_dependency):
    emails = emails.addresses

    html = f"""
        <style>
            body {{
                font-family: Arial, sans-serif;
                background-color: #f9f9f9;
                color: #333;
                padding: 20px;
                margin: 0;
            }}
            .container {{
                background: #fff;
                border-radius: 8px;
                box-shadow: 0 2px 8px rgba(0,0,0,0.05);
                padding: 30px;
                max-width: 600px;
                margin: 20px auto;
            }}
            h1 {{
                color: #4F8A8B;
                font-size: 2em;
                margin-bottom: 16px;
            }}
            p {{
                font-size: 16px;
                line-height: 1.6;
            }}
            @media (max-width: 600px) {{
                .container {{
                    padding: 15px;
                    max-width: 95vw;
                }}
                h1 {{
                    font-size: 1.5em;
                }}
                p {{
                    font-size: 15px;
                }}
            }}
        </style>
        <div class="container">
            <h1>Welcome to the App, {current_user.username}!</h1>
            <p>Hi {current_user.username} ({current_user.email}),</p>
            <p>We're excited to have you join our platform. Our app helps you manage your books, track your reading progress, and connect with other book lovers.</p>
            <p>Explore your dashboard, add your favorite books, and start your reading journey today!</p>
            <p>Best regards,<br>The App Team</p>
        </div>
    """
    subject = "Welcome to our app"

    message = create_message(recipients=emails, subject=subject, body=html)
    await mail.send_message(message)

    return {"message": "Email sent successfully"}


@auth_router.post("/password-reset-request")
async def password_reset_request(email_data: PasswordResetRequestModel, session: get_session_dependency):
    email = email_data.email
    
    # Check if user exists
    user = await user_service.get_user_by_email(session, email)
    if not user:
        raise UserNotFound()

    token = create_url_safe_token({"email": email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/password-reset-confirm/{token}"

    html_message = f"""
    <style>
        body {{
            font-family: 'Segoe UI', Arial, sans-serif;
            background-color: #f4f6f8;
            color: #222;
            margin: 0;
            padding: 0;
        }}
        .container {{
            background: #fff;
            border-radius: 10px;
            box-shadow: 0 4px 16px rgba(0,0,0,0.07);
            padding: 32px;
            max-width: 500px;
            margin: 40px auto;
        }}
        h1 {{
            color: #4F8A8B;
            font-size: 2em;
            margin-bottom: 18px;
        }}
        p {{
            font-size: 16px;
            line-height: 1.7;
        }}
        .reset-btn {{
            display: inline-block;
            background: #4F8A8B;
            color: #fff;
            padding: 12px 28px;
            border-radius: 6px;
            text-decoration: none;
            font-weight: 600;
            margin-top: 18px;
            transition: background 0.2s;
        }}
        .reset-btn:hover {{
            background: #357a7b;
        }}
        @media (max-width: 600px) {{
            .container {{
                padding: 16px;
                max-width: 98vw;
            }}
            h1 {{
                font-size: 1.4em;
            }}
            p {{
                font-size: 15px;
            }}
        }}
    </style>
    <div class="container">
        <h1>Reset Your Password</h1>
        <p>Hi {user.username} ({user.email}),</p>
        <p>We received a request to reset your password for your Bookly account.</p>
        <p>To reset your password, please click the button below:</p>
        <a href="{link}" class="reset-btn">Reset Password</a>
        <p>If you did not request a password reset, please ignore this email. Your password will remain unchanged.</p>
        <p>This link will expire in an hour for security purposes.</p>
        <p>Best regards,<br>The Bookly Team</p>
    </div>
    """
    subject = "Reset Your Password"

    message = create_message(recipients=[email], subject=subject, body=html_message)
    await mail.send_message(message)
    
    return JSONResponse(
        content={
            "message": "Please check your email for instructions to reset your password",
        },
        status_code=status.HTTP_200_OK,
    )


@auth_router.post("/password-reset-confirm/{token}")
async def reset_account_password(
    token: str,
    passwords: PasswordResetConfirmModel,
    session: get_session_dependency,
):
    new_password = passwords.new_password
    confirm_password = passwords.confirm_new_password

    if new_password != confirm_password:
        raise PasswordMismatch()

    token_data = decode_url_safe_token(token)

    user_email = token_data.get("email")

    if not user_email:
        raise InvalidToken()

    user = await user_service.get_user_by_email(session, user_email)

    if not user:
        raise UserNotFound()

    passwd_hash = generate_hash_password(new_password)
    user_password = UserUpdateSchema(password_hash=passwd_hash)
    await user_service.update_user(session, user, user_password)

    return JSONResponse(
        content={"message": "Password reset Successfully"},
        status_code=status.HTTP_200_OK,
    )




@user_router.get("/", response_model=UsersResponseSchema, dependencies=[admin_role_checker])
async def get_all_users(session: get_session_dependency, limit: int = 10, offset: int = 0) -> UsersResponseSchema:
    users_list = await user_service.get_all_users(session, limit=limit, offset=offset)
    return {"users": users_list , "total": len(users_list)}

@user_router.get("/{user_id}", response_model=User, dependencies=[admin_role_checker])
async def get_user_by_id(user_id: str, session: get_session_dependency) -> User:
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if user:
            return user 
        raise UserNotFound()
    except ValueError:
        raise InvalidUUIDFormat()

@user_router.get("/{email}", response_model=User, dependencies=[admin_role_checker])
async def get_user_by_email(email: str, session: get_session_dependency) -> User:
    user = await user_service.get_user_by_email(session, email)
    if user:
        return user
    raise UserNotFound()

@user_router.get("/{user_id}", response_model=User, dependencies=[admin_role_checker])
async def get_user(user_id: str, session: get_session_dependency) -> User:
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if user:
            return user 
        raise UserNotFound()
    except ValueError:
        raise InvalidUUIDFormat()
    
@user_router.patch("/{user_id}", response_model=User, dependencies=[admin_role_checker])
async def update_user(user_id: str, user_update_data: UserUpdateSchema, session: get_session_dependency) -> User:
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if not user:
            raise UserNotFound()

        updated_user = await user_service.update_user(session, user, user_update_data)
        return updated_user
    except ValueError:
        raise InvalidUUIDFormat()
    
@user_router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[admin_role_checker])
async def delete_user(user_id: str, session: get_session_dependency):
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if not user:
            raise UserNotFound()

        await user_service.delete_user(session, user)
    except ValueError:
        raise InvalidUUIDFormat()
    return JSONResponse(content={"message": f"User with ID {user_id} has been deleted."})