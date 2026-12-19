"""Weekly inbound vs outbound message volume for the cooperation mailbox.

Business mail = the counterparty is not internal/noise/service/supplier/media
(rules from data/labels.csv, same as analyze.py) and the message is not an
auto-reply. Run: python3 -I scripts/activity.py
"""
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analyze import AUTO_SUBJ, DB, NOISE_LOCAL, OUT, label_for, load_labels, plt, pd  # noqa: E402

NON_BUSINESS = {"internal", "noise", "service", "supplier", "media"}
WINDOW_START = pd.Timestamp("2026-09-18", tz="UTC")  # last 3 months
PREV_START = pd.Timestamp("2026-06-18", tz="UTC")


def main() -> None:
    labels = load_labels()
    df = pd.read_sql("SELECT date_utc, direction, from_addr, counterparty, subject FROM msg", sqlite3.connect(DB))
    df["ts"] = pd.to_datetime(df.date_utc, utc=True)
    role = df.counterparty.fillna("").map(lambda a: label_for(a, labels).get("role", ""))
    auto = df.subject.fillna("").str.contains(AUTO_SUBJ) | df.from_addr.fillna("").str.match(NOISE_LOCAL)
    df["business"] = ~role.isin(NON_BUSINESS) & ~auto & (df.counterparty.fillna("") != "")

    def weekly(sub):
        w = sub.groupby([pd.Grouper(key="ts", freq="W-MON", label="left", closed="left"), "direction"]).size()
        return w.unstack(fill_value=0).reindex(columns=["in", "out"], fill_value=0)

    all_w = weekly(df)
    biz_w = weekly(df[df.business]).reindex(all_w.index, fill_value=0)  # keep empty weeks as 0
    fig, axes = plt.subplots(2, 1, figsize=(16, 9), sharex=True)
    for ax, w, title in [(axes[0], all_w, "All messages"), (axes[1], biz_w, "Business only (no noise, services, suppliers, auto-replies)")]:
        ax.plot(w.index, w["in"], marker="o", ms=3, label="Inbound", color="#2a6fdb")
        ax.plot(w.index, w["out"], marker="o", ms=3, label="Outbound", color="#e8833a")
        ax.axvspan(WINDOW_START, w.index.max() + pd.Timedelta(days=3), color="#999", alpha=0.12, label="Last 3 months")
        ax.set_title(title, loc="left")
        ax.set_ylabel("messages / week")
        ax.grid(alpha=0.3)
        ax.legend(loc="upper left")
    import matplotlib.dates as mdates
    axes[1].xaxis.set_major_locator(mdates.WeekdayLocator(byweekday=mdates.MO))
    axes[1].xaxis.set_major_formatter(mdates.DateFormatter("%d.%m.%y"))
    axes[1].tick_params(axis="x", labelrotation=90, labelsize=7)
    axes[0].tick_params(axis="x", labelbottom=False)
    axes[1].set_xlim(all_w.index.min() - pd.Timedelta(days=3), all_w.index.max() + pd.Timedelta(days=3))
    fig.suptitle("cooperation@ — weekly inbound vs outbound (last week is partial)")
    fig.tight_layout()
    fig.savefig(OUT / "activity_weekly.png", dpi=130)

    # Period comparison: last 3 months vs the 3 months before.
    rows = []
    for name, sub in [("all", df), ("business", df[df.business])]:
        for period, a, b in [("prev 3m (18.06–17.09)", PREV_START, WINDOW_START),
                             ("last 3m (18.09–18.12)", WINDOW_START, pd.Timestamp("2026-12-19", tz="UTC"))]:
            p = sub[(sub.ts >= a) & (sub.ts < b)]
            rows.append({"set": name, "period": period, "in": (p.direction == "in").sum(),
                         "out": (p.direction == "out").sum()})
    cmp_ = pd.DataFrame(rows)
    cmp_["total"] = cmp_["in"] + cmp_["out"]
    cmp_["out/in"] = (cmp_["out"] / cmp_["in"]).round(2)
    print(cmp_.to_string(index=False))

    monthly = df.groupby([df.ts.dt.strftime("%Y-%m"), "direction", "business"]).size().unstack([2, 1], fill_value=0)
    print("\nMonthly (business True/False x in/out):")
    print(monthly.to_string())
    biz_w.to_csv(OUT / "activity_weekly_business.csv")
    all_w.to_csv(OUT / "activity_weekly_all.csv")


if __name__ == "__main__":
    main()
