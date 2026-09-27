from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import (
    BooleanField,
    Case,
    Exists,
    F,
    OuterRef,
    Prefetch,
    Sum,
    When,
)
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.translation import gettext_lazy as _
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    UpdateView,
)

from gym_sessions.models import GymSession
from gyms.models import Gym
from memberships.models import Membership, Status
from attendances.models import Attendance

from .forms import MemberCreationForm, MemberUpdateForm
from .models import Member


import jdatetime
from django.utils import timezone

from django.core.exceptions import ValidationError


class GetGymMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        self.gym = get_object_or_404(Gym, pk=kwargs["gym_pk"], owner=request.user)
        return super().dispatch(request, *args, **kwargs)


class CreateMember(GetGymMixin, CreateView):
    model = Member
    template_name = "members/create_member.html"
    form_class = MemberCreationForm

    def get_success_url(self):
        return self.gym.get_management_url()

    def form_valid(self, form):
        form.instance.gym = self.gym
        response = super().form_valid(form)
        messages.success(
            self.request, _(f"{self.object.name} با موفقیت به باشگاه اضافه شد.")
        )
        return response

    # to pass gym to the form to use it in clean_phone_number.
    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs


class UpdateMember(GetGymMixin, UpdateView):
    model = Member
    form_class = MemberUpdateForm
    template_name = "members/create_member.html"

    def get_queryset(self):
        return Member.objects.filter(gym=self.gym)

    def get_success_url(self):
        return self.object.get_absolute_url()

    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, _(f"{self.object.name} با موفقیت ویرایش شد."))
        if "status" in form.changed_data:
            self.update_memberships_status(form)
        return response

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["gym"] = self.gym
        return kwargs

    def update_memberships_status(self, form):
        memberships = self.object.memberships.exclude(status=Status.DEACTIVATED)

        if self.object.status == Status.DEACTIVATED.value:
            memberships.update(status=Status.DEACTIVATED.value)
        else:
            Membership.objects.create(
                member=self.object,
                fee_amount=self.object.gym.monthly_fee,
                end_date=None,
            )


class DeleteMember(LoginRequiredMixin, DeleteView):
    model = Member
    template_name = "delete.html"

    def get_success_url(self):
        return self.gym.get_management_url()

    def form_valid(self, form):
        full_name = self.object.name
        self.gym = self.object.gym
        response = super().form_valid(form)
        messages.success(self.request, _(f"{full_name} با موفقیت حذف شد."))
        return response

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .filter(
                gym__owner=self.request.user,
                gym__slug=self.kwargs["gym_slug"],
                gym__pk=self.kwargs["gym_pk"],
            )
            .select_related("gym")
        )


class MemberDetails(LoginRequiredMixin, DetailView):
    model = Member
    template_name = "members/member_details.html"
    context_object_name = "member"

    def get_queryset(self):
        overdue_memberships = (
            Membership.objects.filter(member=OuterRef("pk"))
            .exclude(status=Status.DEACTIVATED.value)
            .annotate(total_paid=Sum("payments__amount", default=0))
            .filter(fee_amount__gt=F("total_paid"))
        )

        return (
            Member.objects.filter(
                gym__owner=self.request.user,
                gym__slug=self.kwargs["gym_slug"],
                slug=self.kwargs["member_slug"],
            )
            .select_related("gym")
            .prefetch_related(
                Prefetch(
                    "memberships",
                    queryset=Membership.objects.annotate(
                        total_paid=Sum("payments__amount", default=0)
                    )
                    .annotate(due_value=F("fee_amount") - F("total_paid"))
                    .annotate(
                        is_over_due=Case(
                            When(due_value__gt=0, then=True),
                            default=False,
                            output_field=BooleanField(),
                        )
                    ),
                )
            )
            .annotate(is_over_due=Exists(overdue_memberships))
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["memberships"] = self.object.memberships.order_by(
            "status", "-start_date"
        ).all()
        return context


# class MemberAttendanceDetails(GetGymMixin, DetailView):
#     model = Member
#     template_name = "members/session_attendance_details.html"
#     context_object_name = "member"

#     # Jalali Month Names
#     JALALI_MONTH_NAMES = [
#         "فروردین",
#         "اردیبهشت",
#         "خرداد",
#         "تیر",
#         "مرداد",
#         "شهریور",
#         "مهر",
#         "آبان",
#         "آذر",
#         "دی",
#         "بهمن",
#         "اسفند",
#     ]

#     def calculate_days(self, month, j_year):
#         if 1 <= month <= 6:
#             return 31
#         if 7 <= month <= 11:
#             return 30
#         return 30 if j_year.isleap() else 29

#     def get_date_info(self):
#         j_today = jdatetime.date.today()

#         # Get requested month and year from GET params
#         try:
#             month = int(self.request.GET.get("m", j_today.month))
#             if not (1 <= month <= 12):
#                 month = j_today.month
#         except (ValueError, TypeError):
#             month = j_today.month

#         try:
#             year = int(self.request.GET.get("y", j_today.year))
#         except (ValueError, TypeError):
#             year = j_today.year

#         days = self.calculate_days(month, year)

#         # Date range for query
#         j_first = jdatetime.date(year=year, month=month, day=1)
#         j_last = jdatetime.date(year=year, month=month, day=days)

#         g_date_first = j_first.togregorian()
#         g_date_last = j_last.togregorian()

#         # Prev / Next Month Calculations
#         prev_month = 12 if month == 1 else month - 1
#         prev_year = year - 1 if month == 1 else year

#         next_month = 1 if month == 12 else month + 1
#         next_year = year + 1 if month == 12 else year

#         return {
#             "g_date_first": g_date_first,
#             "g_date_last": g_date_last,
#             "days": days,
#             "current_month": month,
#             "current_year": year,
#             "month_name": self.JALALI_MONTH_NAMES[month - 1],
#             "prev_month": prev_month,
#             "prev_year": prev_year,
#             "next_month": next_month,
#             "next_year": next_year,
#             "is_current_month": (month == j_today.month and year == j_today.year),
#         }

#     def get_queryset(self):
#         date_info = self.get_date_info()

#         # Base queryset with gym filtering and prefetch
#         return Member.objects.filter(
#             gym=self.gym
#         ).prefetch_related(
#             Prefetch(
#                 "session_attendance",
#                 queryset=Attendance.objects.filter(
#                     date__range=(date_info["g_date_first"], date_info["g_date_last"])
#                 ),
#                 to_attr="month_attendances",  # Avoids triggering extra queries in template
#             )
#         )

#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)
#         date_info = self.get_date_info()

#         # Map Attendance dates to a set for fast O(1) lookup in template/helper
#         attended_dates = {
#             att.date for att in getattr(self.object, "month_attendances", [])
#         }

#         # Build list of daily statuses for template loop
#         j_first = jdatetime.date(
#             date_info["current_year"], date_info["current_month"], 1
#         )
#         days_list = []
#         for day_num in range(1, date_info["days"] + 1):
#             j_date = jdatetime.date(
#                 date_info["current_year"], date_info["current_month"], day_num
#             )
#             g_date = j_date.togregorian()
#             days_list.append(
#                 {
#                     "day_number": day_num,
#                     "jalali_date": j_date,
#                     "weekday_name": j_date.strftime("%a"),
#                     "attended": g_date in attended_dates,
#                     "is_future": j_date > jdatetime.date.today(),
#                 }
#             )

#         context.update(
#             {
#                 "date_info": date_info,
#                 "days_list": days_list,
#                 "total_attended": len(attended_dates),
#             }
#         )
#         return context


# class MemberAttendanceDetails(GetGymMixin, ListView):
#     model = Member
#     template_name = "members/session_attendance_details.html"
#     context_object_name = "member"

#     def calculate_days(self, month, j_today):
#         if 1 <= month <= 6:
#             return 31

#         if 7 <= month <= 11:
#             return 30

#         return 30 if j_today.isleap() else 29

#     def get_date(self):

#         j_today = jdatetime.datetime.today()

#         month = self.request.GET.get("m")

#         if month:
#             try:
#                 month = int(month)
#                 if month < 1 or month > 12:
#                     month = j_today.month
#             except:
#                 month = j_today.month
#         else:
#             month = j_today.month

#         days = self.calculate_days(month, j_today)

#         j_first = jdatetime.date(year=j_today.year, month=month, day=1)

#         j_last = jdatetime.date(year=j_today.year, month=month, day=days)

#         g_date_first = jdatetime.date.togregorian(j_first)
#         g_date_last = jdatetime.date.togregorian(j_last)

#         return g_date_first, g_date_last, days

#     def get_queryset(self):

#         g_date_first, g_date_last, _ = self.get_date()

#         return get_object_or_404(
#             Member.objects.prefetch_related(
#                 Prefetch(
#                     "session_attendance",
#                     Attendance.objects.filter(
#                         # session=F("member__session"),
#                         date__range=(g_date_first, g_date_last),
#                     ),
#                 )
#             ),
#             gym=self.gym,
#             pk=self.kwargs["pk"],
#             slug=self.kwargs["member_slug"],
#         )

#     def get_context_data(self, **kwargs):
#         _, _, days = self.get_date()
#         context = super().get_context_data(**kwargs)
#         context["month_days"] = days
#         return context


class MemberAttendanceDetails(GetGymMixin, DetailView):
    model = Member
    template_name = "members/attendance_details.html"
    context_object_name = "member"

    JALALI_MONTH_NAMES = [
        "فروردین",
        "اردیبهشت",
        "خرداد",
        "تیر",
        "مرداد",
        "شهریور",
        "مهر",
        "آبان",
        "آذر",
        "دی",
        "بهمن",
        "اسفند",
    ]

    def calculate_days(self, month, j_year):
        if 1 <= month <= 6:
            return 31
        if 7 <= month <= 11:
            return 30
        return 30 if jdatetime.date(j_year, 1, 1).isleap() else 29

    def get_date_info(self):
        j_today = jdatetime.date.today()

        try:
            month = int(self.request.GET.get("m", j_today.month))
            if not (1 <= month <= 12):
                month = j_today.month
        except (ValueError, TypeError):
            month = j_today.month

        # Calculate appropriate year relative to today's date
        # If requested month is in the future relative to current month, assume previous year
        if month > j_today.month:
            year = j_today.year - 1
        else:
            year = j_today.year

        days = self.calculate_days(month, year)

        j_first = jdatetime.date(year=year, month=month, day=1)
        j_last = jdatetime.date(year=year, month=month, day=days)

        g_date_first = j_first.togregorian()
        g_date_last = j_last.togregorian()

        # Month cycling (1 to 12 only in URL parameters)
        prev_month = 12 if month == 1 else month - 1
        next_month = 1 if month == 12 else month + 1

        return {
            "g_date_first": g_date_first,
            "g_date_last": g_date_last,
            "days": days,
            "current_month": month,
            "current_year": year,
            "month_name": self.JALALI_MONTH_NAMES[month - 1],
            "prev_month": prev_month,
            "next_month": next_month,
        }

    def get_object(self, queryset=None):
        date_info = self.get_date_info()

        # Single member lookup with prefetched session Attendance range
        return get_object_or_404(
            Member.objects.filter(gym=self.gym).prefetch_related(
                Prefetch(
                    "session_attendance",
                    queryset=Attendance.objects.filter(
                        date__range=(
                            date_info["g_date_first"],
                            date_info["g_date_last"],
                        )
                    ),
                    to_attr="month_attendances",
                )
            ),
            pk=self.kwargs["pk"],
            slug=self.kwargs["member_slug"],
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        date_info = self.get_date_info()

        # Build map of Gregorian date -> status (1 = Present, 0 = Absent)
        attendance_map = {
            att.date: att.status
            for att in getattr(self.object, "month_attendances", [])
        }

        days_list = []
        present_count = 0
        absent_count = 0
        unrecorded_count = 0

        for day_num in range(1, date_info["days"] + 1):
            j_date = jdatetime.date(
                date_info["current_year"], date_info["current_month"], day_num
            )
            g_date = j_date.togregorian()

            status = attendance_map.get(g_date, None)

            if status == 1:
                status_label = "Present"
                status_code = "present"
                present_count += 1
            elif status == 0:
                status_label = "Absent"
                status_code = "absent"
                absent_count += 1
            else:
                status_label = "Not Recorded"
                status_code = "none"
                unrecorded_count += 1

            days_list.append(
                {
                    "day_number": day_num,
                    "jalali_date": j_date,
                    "weekday_name": j_date.strftime("%a"),
                    "status": status,
                    "status_code": status_code,
                    "status_label": status_label,
                }
            )

        context.update(
            {
                "date_info": date_info,
                "days_list": days_list,
                "present_count": present_count,
                "absent_count": absent_count,
                "unrecorded_count": unrecorded_count,
            }
        )
        return context
