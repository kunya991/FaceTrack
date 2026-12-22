from datetime import datetime
from django.shortcuts import render
from django.urls import path
from django.views.decorators.http import require_http_methods
from zhans.shifts import shift_duration

# Synthetic examples only. No access to the employee directory or the camera.
CASES = {
    "night": ("Алия Тестова", "Ночная смена", "2026-04-12T22:00", "2026-04-13T06:00"),
    "day": ("Данияр Примеров", "Дневная смена", "2026-04-13T09:00", "2026-04-13T17:30"),
    "open": ("Мира Демо", "Открытая смена", "2026-04-13T10:15", None),
    "unknown": ("Неизвестное лицо", "Отказ во входе", None, None),
}


@require_http_methods(["GET", "POST"])
def index(request):
    key = request.POST.get("case") if request.method == "POST" else None
    if key is not None and key not in CASES:
        return render(request, "index.html", {"cases": CASES}, status=400)
    context = {"cases": CASES, "selected": key}
    if key:
        name, _, raw_start, raw_end = CASES[key]
        context.update(name=name, granted=bool(raw_start))
        if raw_start:
            start = datetime.fromisoformat(raw_start)
            end = datetime.fromisoformat(raw_end) if raw_end else None
            duration = shift_duration(start, end)
            label = "Смена открыта"
            if duration is not None:
                hours, minutes = divmod(int(duration.total_seconds()) // 60, 60)
                label = f"{hours} ч {minutes:02d} мин"
            context.update(start=start.strftime("%d.%m · %H:%M"),
                           end=end.strftime("%d.%m · %H:%M") if end else "Не отмечен",
                           duration=label)
    return render(request, "index.html", context)


urlpatterns = [path("", index, name="demo")]

from .story import walkthrough
urlpatterns.append(path("story/", walkthrough, name="story"))
