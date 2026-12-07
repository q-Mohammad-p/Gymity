from django.db.models import Q

from accounts.models import Role, User


class MembersService:
    @staticmethod
    def get_all_customers():
        return User.objects.filter(
            role=Role.CUSTOMER,
            is_active=True,
        )

    @staticmethod
    def get_all_admins():
        return User.objects.filter(
            Q(role=Role.ADMIN) | Q(role=Role.SUPER_ADMIN),
            is_active=True,
        )

    @staticmethod
    def get_all_gym_owners():
        return User.objects.filter(
            role=Role.GYM_OWNER,
            is_active=True,
        )

    @staticmethod
    def get_users(recipient_role):
        if (
            recipient_role == Role.SUPER_ADMIN.value
            or recipient_role == Role.ADMIN.value
        ):
            return MembersService.get_all_admins()
        if recipient_role == Role.CUSTOMER:
            return MembersService.get_all_customers()

        return MembersService.get_all_gym_owners()
