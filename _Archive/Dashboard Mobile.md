---
cssclasses:
  - dashboard-mobile
---

# Today

*`= dateformat(date(today), "EEEE, MMMM d")` · Week `= dateformat(date(today), "W")`*

## 📅 Schedule

```gcal-events
from: today
period: 1d
view: agenda
empty: No events today
```

## ✅ Tasks

```tasks
not done
(due before tomorrow) OR (scheduled before tomorrow) OR (starts before tomorrow)
sort by priority
limit 5
```

## 🔥 Habits

- [ ] Morning routine
- [ ] Exercise (20+ min)
- [ ] Read (15+ min)
- [ ] Journal

## Jump to

- 📓 [[Daily Notes|Today's note]]  ·  🎯 [[Goals/Q4 Focus|This week]]

## ⚡ Quick capture

_Jot things here and sort them later._

- 

---

> [!tip] Tips
> - Use `Cmd/Ctrl+P` → "Open today's daily note" to jump to today's entry (requires Periodic Notes plugin).
> - The Schedule block needs the "Google Calendar Agenda" plugin installed and authorized on desktop first.
> - Set this as your mobile homepage: Settings → Homepage → toggle "Separate mobile homepage" → set to `Dashboard Mobile`.
