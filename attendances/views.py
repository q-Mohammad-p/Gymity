import jdatetime
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import OuterRef, Prefetch, Subquery
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.views import View
from django.views.generic import FormView, TemplateView, UpdateView

from gym_sessions.models import GymSession
from gyms.models import Gym
from members.models import Member
from attendances.forms import AttendanceForm

from .models import Attendance


class GetSessionMixin(LoginRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        self.gym = get_object_or_404(
            Gym, owner=request.user, pk=kwargs["gym_pk"], slug=kwargs["gym_slug"]
        )
        self.gym_session = get_object_or_404(
            GymSession,
            gym=self.gym,
            slug=kwargs["session_slug"],
            pk=kwargs["session_pk"],
        )
        return super().dispatch(request, *args, **kwargs)


class AttendanceView(GetSessionMixin, FormView):
    template_name = "attendance/attendance_page.html"
    form_class = AttendanceForm

    def get_success_url(self):
        return self.gym_session.get_absolute_url()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["gym_session"] = self.gym_session
        context["gym"] = self.gym
        return context

    def get_members(self):
        attendance_status = Attendance.objects.filter(
            member=OuterRef("pk"), date=timezone.localdate()
        ).values("status")

        return Member.objects.filter(session=self.gym_session).annotate(
            attendance_status=Subquery(attendance_status)
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs["members"] = self.get_members()
        return kwargs

    def form_valid(self, form):

        try:
            for member_id, status in form.cleaned_data.items():
                if status:
                    Attendance.objects.update_or_create(
                        member_id=member_id,
                        date=timezone.localdate(),
                        defaults={"status": int(status)},
                    )
        except Exception:
            messages.error(self.request, _("خطایی رخ داده است. لطفا دوباره تلاش کنید."))
            return self.form_invalid(form)

        messages.success(self.request, _("حضور و غیاب با موفقیت ثبت شد."))

        return super().form_valid(form)


# class AttendanceHistoryView(GetSessionMixin, TemplateView):
#     template_name = "session_attendance/session_attendance_history.html"

#     def get_jalali_month_info(self):
#         jalali_today = jdatetime.datetime.now().date()
#         jalali_first = jdatetime.date(jalali_today.year, jalali_today.month, 1)

#         # Determine total days in the current Jalali month
#         if jalali_today.month <= 6:
#             days_in_month = 31
#         elif jalali_today.month <= 11:
#             days_in_month = 30
#         else:
#             days_in_month = 30 if jalali_first.isleap() else 29

#         gregorian_start = jdatetime.date.togregorian(jalali_first)

#         return jalali_first, gregorian_start, days_in_month

#     def get_context_data(self, **kwargs):
#         context = super().get_context_data(**kwargs)

#         jalali_first, gregorian_start, days_in_month = self.get_jalali_month_info()

#         # 1. Fetch members and prefetch their Attendance from start of the month.
#         # to_attr="monthly_attendances" attaches a list of Attendance objects
#         # to each member (e.g., member.monthly_attendances)
#         members = Member.objects.filter(session=self.gym_session).prefetch_related(
#             Prefetch(
#                 "session_attendance",
#                 queryset=Attendance.objects.filter(
#                     date__gte=gregorian_start, session=self.gym_session
#                 ),
#                 to_attr="monthly_attendances",
#             )
#         )

#         # 2. Build list of all days in current Jalali month with Gregorian equivalents
#         month_days = []
#         for day in range(1, days_in_month + 1):
#             j_date = jdatetime.date(jalali_first.year, jalali_first.month, day)
#             g_date = jdatetime.date.togregorian(j_date)
#             month_days.append(
#                 {
#                     "day_number": day,
#                     "gregorian_str": g_date.strftime("%Y-%m-%d"),
#                 }
#             )

#         # 3. Attach a set of formatted Attendance dates to each member
#         for member in members:
#             # Here 'Attendance' (or 'att') is declared in the 'for ... in' loop.
#             # It represents a single Attendance object from member.monthly_attendances.
#             member.attended_dates_set = {
#                 Attendance.date.strftime("%Y-%m-%d"): Attendance
#                 for Attendance in member.monthly_attendances
#             }

#         context["members"] = members
#         context["month_days"] = month_days
#         context["current_month_name"] = jalali_first.strftime("%b %Y")
#         return context


class AttendanceHistoryView(GetSessionMixin, TemplateView):
    template_name = "attendance/attendance_history.html"

    def get_jalali_month_info(self):
        jalali_today = jdatetime.datetime.now().date()
        jalali_first = jdatetime.date(
            jalali_today.year, jalali_today.month, 1, locale=jdatetime.FA_LOCALE
        )

        if jalali_today.month <= 6:
            days_in_month = 31
        elif jalali_today.month <= 11:
            days_in_month = 30
        else:
            days_in_month = 30 if jalali_first.isleap() else 29

        gregorian_start = jdatetime.date.togregorian(jalali_first)

        return jalali_first, gregorian_start, days_in_month

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        jalali_first, gregorian_start, days_in_month = self.get_jalali_month_info()

        members = Member.objects.filter(session=self.gym_session).prefetch_related(
            Prefetch(
                "session_attendance",
                queryset=Attendance.objects.filter(date__gte=gregorian_start),
                to_attr="monthly_attendances",
            )
        )

        month_days = [day for day in range(1, days_in_month + 1)]

        members = {
            member: {
                jdatetime.date.fromgregorian(date=Attendance.date).day: Attendance
                for Attendance in member.monthly_attendances
            }
            for member in members
        }

        context["members"] = members
        context["month_days"] = month_days
        context["current_month_name"] = jalali_first.strftime("%b %Y")
        context["gym"] = self.gym
        context["gym_session"] = self.gym_session
        return context


class AttendanceUpdate(GetSessionMixin, UpdateView):
    template_name = "attendance/session_attendance_update.html"
    model = Attendance
    fields = ["status"]

    def get_queryset(self):
        return Attendance.objects.filter(member__gym=self.gym)

    def get_success_url(self):
        return reverse(
            "gyms:gym_sessions:session_attendance:attendance_history",
            kwargs={
                "gym_pk": self.gym_session.gym.pk,
                "gym_slug": self.gym_session.gym.slug,
                "session_pk": self.gym_session.pk,
                "session_slug": self.gym_session.slug,
            },
        )

    def form_valid(self, form):
        response = super().form_valid(form)

        messages.success(self.request, _("وضعیت حضور و غیاب با موفقیت ویرایش شد."))

        return response
