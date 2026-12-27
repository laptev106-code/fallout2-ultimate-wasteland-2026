"""Medicine V2: update only agreed survival_rest.msg records (FIX-169 kept)."""
import re

V2 = {
    "russian": {
        110: "Первая помощь без аптечки не лечит выше %d%% здоровья.",
        122: "Бой окончен. Лёгкие раны: перевязка или стимпак; тяжёлые: Доктор или суперстимпак. Роботы: Ремонт.",
        126: "Подойдите ближе: цель должна быть рядом и на том же уровне.",
        127: "Для Первой помощи нужно 2 ОД.",
        128: "Критический провал перевязки: потеряно %d ОЗ.",
        129: "В медицинском наборе не осталось зарядов.",
        130: "Вы слишком устали. Поспите не менее 6 ч или используйте Первую помощь.",
        131: "Вашей выносливости хватит ещё на одну процедуру.",
        132: "Вашей выносливости хватит ещё на пару процедур.",
        133: "%s без сознания. До гибели осталось %d сек.",
        134: "Поторопитесь! %s без сознания: осталось %d сек.",
        135: "Рана слишком тяжёлая (глубина %d ОЗ). Нужен Доктор или суперстимпак.",
        136: "В медицинском наборе не осталось зарядов.",
        137: "Недостаточно навыка Доктор (%d/%d). Нужен набор или суперстимпак.",
        138: "Напарник без сознания и не может говорить.",
    },
    "english": {
        110: "First Aid without a kit cannot heal above %d%% HP.",
        122: "Combat ended. Light wounds: First Aid or Stimpak; severe: Doctor or Super Stimpak. Robots: Repair.",
        126: "Move closer: the target must be adjacent and on the same elevation.",
        127: "First Aid requires 2 AP.",
        128: "Critical First Aid failure: %d HP lost.",
        129: "The medical kit has no charges left.",
        130: "You are too exhausted. Sleep for at least 6 hours or use First Aid.",
        131: "You have enough endurance for one more treatment.",
        132: "You have enough endurance for a couple more treatments.",
        133: "%s is unconscious. %d seconds to help.",
        134: "Hurry! %s is unconscious, with %d seconds left.",
        135: "The wound is too severe (depth %d HP). Use Doctor or a Super Stimpak.",
        136: "The medical kit has no charges left.",
        137: "Doctor skill too low (%d/%d). Use a medical bag or a Super Stimpak.",
        138: "An unconscious companion cannot talk.",
    },
}
BASE_IDS = {100, 101, 102, 103, 110, 111, 120, 121, 122, 123, 124, 125}
RECORD = re.compile(r"^\{([0-9]+)\}\{([^{}]*)\}\{([^{}]*)\}$")
FORMATS = {110: ["%d", "%%"], 128: ["%d"], 133: ["%s", "%d"], 134: ["%s", "%d"], 135: ["%d"], 137: ["%d", "%d"]}

def records(text):
    result = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        m = RECORD.fullmatch(line)
        if not m:
            raise ValueError(f"Invalid survival_rest record: {line!r}")
        key = int(m[1])
        if key in result:
            raise ValueError(f"Repeated survival_rest key: {key}")
        result[key] = (m[2], m[3])
    return result

def survival_rest_v2(text, lang):
    edits = V2[lang]
    old = records(text)
    if set(old) != BASE_IDS:
        raise ValueError(f"Unexpected survival_rest base keys: {sorted(old)}")
    for key, msg in edits.items():
        # A stray percent or the wrong printf order can affect the game formatter.
        tokens = re.findall(r"%[ds%]|%", msg)
        if tokens != FORMATS.get(key, []):
            raise ValueError(f"Unexpected printf sequence: {lang}/{key}/{tokens}")
        msg.encode("cp1251" if lang == "russian" else "ascii")
    sep = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines()
    for i, line in enumerate(lines):
        m = RECORD.fullmatch(line)
        if m and int(m[1]) in {110, 122}:
            key = int(m[1])
            lines[i] = f"{{{key}}}{{{m[2]}}}{{{edits[key]}}}"
    while lines and not lines[-1]:
        lines.pop()
    for key in range(126, 139):
        lines.extend(("", f"{{{key}}}{{}}{{{edits[key]}}}"))
    output = sep.join(lines) + sep + sep
    new = records(output)
    if set(new) != BASE_IDS | set(range(126, 139)):
        raise ValueError("Incomplete survival_rest V2 IDs")
    for key in BASE_IDS - {110, 122}:
        if old[key] != new[key]:
            raise ValueError(f"Unexpected change to survival_rest key {key}")
    return output
