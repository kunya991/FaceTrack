from datetime import datetime, timedelta
from django.core import signing
from django.http import HttpResponseBadRequest
from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from zhans.shifts import shift_duration

STEPS = [
    ("Вход сотрудника", "Имитировать распознавание", "В демо камера отключена. Используются только вымышленные данные."),
    ("Вход разрешён", "Начать смену", "Личность подтверждена в деморежиме. Смена ещё не началась."),
    ("Смена началась", "Перейти к утру", "Начало зафиксировано в 22:00. Переведём тестовые часы на следующее утро."),
    ("Смена продолжается", "Завершить смену", "Наступило 13 апреля. Ночная смена остаётся открытой, пока сотрудник её не завершит."),
    ("Смена завершена", "Открыть отчёт", "С 22:00 до полуночи прошло 2 часа, после полуночи ещё 6 часов."),
    ("Отчёт по сменам", "Показать расчёт", "В отчёте видны завершённые и открытые смены. В итог входят только закрытые."),
    ("Итоги за 12–13 апреля", "Начать заново", "Две закрытые смены дают 16 часов 30 минут. Открытая смена Миры в расчёт не входит."),
]


def label(elapsed):
    if elapsed is None:
        return "Открыта"
    hours, minutes = divmod(int(elapsed.total_seconds()) // 60, 60)
    return f"{hours} ч {minutes:02d} мин"


@require_http_methods(["GET", "POST"])
def walkthrough(request):
    from .urls import CASES
    step = 0
    if request.method == "POST":
        try:
            step = signing.loads(request.POST.get("stage", ""), salt="facetrack.story", max_age=3600)
        except signing.BadSignature:
            return HttpResponseBadRequest("Сценарий истёк. Откройте /story/ заново.")
    title, action, note = STEPS[step]
    rows = []
    durations = []
    for key in ("night", "day", "open"):
        name, _, start, end = CASES[key]
        elapsed = shift_duration(datetime.fromisoformat(start), datetime.fromisoformat(end) if end else None)
        if elapsed is not None:
            durations.append(elapsed)
        rows.append((name, datetime.fromisoformat(start).strftime("%d.%m · %H:%M"),
                     datetime.fromisoformat(end).strftime("%d.%m · %H:%M") if end else "—",
                     label(elapsed)))
    return render(request, "story.html", dict(hours=[f"{i % 24:02d}:00" for i in range(20, 32)], step=step, title=title, action=action, note=note,
        rows=rows, total=label(sum(durations, timedelta())), stage=signing.dumps((step + 1) % len(STEPS), salt="facetrack.story"),
        hour="06:00" if step >= 3 else "22:00", day=13 if step >= 3 else 12))

