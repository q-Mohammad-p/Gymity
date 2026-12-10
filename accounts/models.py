from django.contrib.auth.models import (
    AbstractBaseUser,
    BaseUserManager,
    Group,
    PermissionsMixin,
)
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.translation import gettext_lazy as _

from validators.validators import (
    iranian_phone_number_validator,
    persian_input_validator,
)


class UserManager(BaseUserManager):
    def create_user(
        self, first_name, last_name, phone_number, role, password, **extra_fields
    ):
        if not first_name:
            raise ValueError(_("First Name Can not be empty."))
        if not last_name:
            raise ValueError(_("Last Name Can not be empty"))
        if not phone_number:
            raise ValueError(_("Phone number Can not be empty"))
        if not password:
            raise ValueError(_("Password Can not be empty."))

        if role == Role.SUPER_ADMIN.value:
            extra_fields.setdefault("is_staff", True)
            extra_fields.setdefault("is_superuser", True)
        elif role == Role.ADMIN.value:
            extra_fields.setdefault("is_staff", True)
            extra_fields.setdefault("is_superuser", False)
        else:
            extra_fields.setdefault("is_staff", False)
            extra_fields.setdefault("is_superuser", False)

        extra_fields.setdefault("is_active", True)

        user = self.model(
            first_name=first_name,
            last_name=last_name,
            phone_number=phone_number,
            role=role,
            **extra_fields,
        )

        user.set_password(password)
        user.save()
        role = Role(role).name
        group = Group.objects.get(name=role)
        user.groups.add(group)

        return user

    def create_superuser(
        self, first_name, last_name, phone_number, role, password, **extra_fields
    ):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(
            first_name=first_name,
            last_name=last_name,
            password=password,
            phone_number=phone_number,
            role=role,
            **extra_fields,
        )


class Role(models.IntegerChoices):
    SUPER_ADMIN = 1, _("مدیر ارشد")
    ADMIN = 2, _("ادمین")
    GYM_OWNER = 3, _("مالک باشگاه")
    CUSTOMER = 4, _("مشتری باشگاه")


class User(AbstractBaseUser, PermissionsMixin):
    first_name = models.CharField(
        _("First name"),
        max_length=100,
        blank=False,
        validators=[persian_input_validator],
    )

    last_name = models.CharField(
        _("Last name"),
        max_length=100,
        blank=False,
        validators=[persian_input_validator],
    )

    phone_number = models.CharField(
        _("Phone number"),
        max_length=13,
        blank=False,
        unique=True,
        validators=[iranian_phone_number_validator],
    )

    role = models.PositiveSmallIntegerField(
        _("نقش"), choices=Role.choices, default=Role.CUSTOMER.value
    )

    created = models.DateTimeField(_("تاریخ ثبت‌نام"), auto_now_add=True, null=False)
    updated = models.DateTimeField(_("تاریخ ویرایش"), auto_now=True)

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS = ["first_name", "last_name", "role"]

    objects = UserManager()

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    is_superuser = models.BooleanField(default=False)

    def __str__(self):
        return "%s %s" % (self.first_name, self.last_name)


class Gender(models.IntegerChoices):
    MALE = (1, _("مرد"))
    FEMALE = (2, _("زن"))


class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    profile_image = models.ImageField(
        _("Profile image"),
        upload_to="profile_images",
        null=True,
        blank=True,
        validators=[FileExtensionValidator(["png", "jpg", "jpeg"])],
    )

    gender = models.SmallIntegerField(
        _("Gender"), choices=Gender.choices, blank=True, null=True
    )

    def __str__(self):
        return "profile for %s" % (self.user)

    def get_absolute_url(self):
        return reverse("accounts:user_profile", kwargs={"pk": self.pk})
