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

from attendances.forms import AttendanceForm
from gym_sessions.models import GymSession
from gyms.models import Gym
from members.models import Member

from .models import Attendance
from dateutil.relativedelta import relativedelta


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



class AttendanceHistoryView(GetSessionMixin, TemplateView):
    template_name = "attendance/attendance_history.html"

    def get_date(self):
        jalali_today = jdatetime.datetime.now().date()

        try:
            month = int(self.request.GET.get("m"))
            if month > 12 or month < 1:
                month = jalali_today.month
        except:
            month = jalali_today.month

        print(month)

        try:
            year = int(self.request.GET.get("y"))
            if year < 1400 or year > 5000:
                year = jalali_today.year
        except:
            year = jalali_today.year

        jalali_first = jdatetime.date(year, month, 1, locale=jdatetime.FA_LOCALE)

        if month <= 6:
            days_in_month = 31
        elif month <= 11:
            days_in_month = 30
        else:
            days_in_month = 30 if jalali_first.isleap() else 29

        jalali_last = jdatetime.date(
            year, month, days_in_month, locale=jdatetime.FA_LOCALE
        )

        gregorian_start = jdatetime.date.togregorian(jalali_first)
        gregorian_last = jdatetime.date.togregorian(jalali_last)


        if month == 1:
            previous_month = 12
            previous_month_year = year - 1
        else:
            previous_month = month - 1
            previous_month_year = year


        if month == 12:
            next_month = 1
            next_month_year = year + 1
        else:
            next_month = month + 1
            next_month_year = year

        previous_year = year - 1


        next_year = year + 1

        return (
            jalali_first,
            gregorian_start,
            gregorian_last,
            days_in_month,
            previous_month,
            previous_month_year,
            next_month,
            next_month_year,
            previous_year,
            next_year,
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        (
            jalali_first,
            gregorian_start,
            gregorian_last,
            days_in_month,
            previous_month,
            previous_month_year,
            next_month,
            next_month_year,
            previous_year,
            next_year,
        ) = self.get_date()

        members = Member.objects.filter(session=self.gym_session).prefetch_related(
            Prefetch(
                "attendance",
                queryset=Attendance.objects.filter(
                    date__range=(gregorian_start, gregorian_last)
                ),
                to_attr="monthly_attendances",
            )
        )

        month_days = range(1, days_in_month + 1)

        members = {
            member: {
                jdatetime.date.fromgregorian(date=attendance.date).day: attendance
                for attendance in member.monthly_attendances
            }
            for member in members
        }

        context["members"] = members
        context["month_days"] = month_days

        context["current_month_name"] = jalali_first.strftime("%b %Y")

        context["previous_month"] = previous_month
        context["previous_month_year"] = previous_month_year

        context["next_month"] = next_month
        context["next_month_year"] = next_month_year

        context["previous_year"] = previous_year
        context["next_year"] = next_year

        context["gym"] = self.gym
        context["gym_session"] = self.gym_session

        context["current_month"] = jalali_first.month
        context["current_year"] = jalali_first.year

        return context


class AttendanceUpdate(GetSessionMixin, UpdateView):
    template_name = "attendance/attendance_update.html"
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
