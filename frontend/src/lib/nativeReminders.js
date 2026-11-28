import { Capacitor } from "@capacitor/core";
import { LocalNotifications } from "@capacitor/local-notifications";
import { askRationale } from "@/lib/permissionRationale";

/**
 * Phone notifications for reminders (Android app only).
 * They are scheduled on the phone itself, so they fire with the app CLOSED.
 *
 * How it works: every time the Reminders page loads its list, we cancel our
 * old scheduled notifications and schedule the upcoming ones again (the next
 * HORIZON_DAYS days; repeating reminders get one notification per occurrence).
 * Limit: if the app is not opened for more than HORIZON_DAYS days, a repeating
 * reminder stops until the app is opened once.
 */
export const nativeReminders = Capacitor.isNativePlatform();

const HORIZON_DAYS = 14;
const DAY_MS = 24 * 60 * 60 * 1000;

// Stable positive 31-bit integer id for (reminder id, occurrence number).
function notificationId(reminderId, k) {
  const s = `${reminderId}#${k}`;
  let h = 2166136261;
  for (let i = 0; i < s.length; i += 1) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return ((h >>> 0) % 2147483646) + 1;
}

export async function hasNativeNotificationPermission() {
  try {
    const perm = await LocalNotifications.checkPermissions();
    return perm.display === "granted";
  } catch {
    return false;
  }
}

/** Ask for notification permission. Returns { ok, exactOk }. */
export async function enableNativeNotifications() {
  let perm = await LocalNotifications.checkPermissions();
  if (perm.display !== "granted") {
    if (!(await askRationale("notifications"))) return { ok: false, exactOk: false };
    perm = await LocalNotifications.requestPermissions();
  }
  if (perm.display !== "granted") return { ok: false, exactOk: false };

  let exactOk = true;
  try {
    const exact = await LocalNotifications.checkExactNotificationSetting();
    exactOk = exact.exact_alarm === "granted";
  } catch {
    // older Android versions have no such setting - treat as fine
  }
  return { ok: true, exactOk };
}

/** Opens the phone's "Alarms & reminders" setting for this app. */
export async function openExactAlarmSettings() {
  try {
    await LocalNotifications.changeExactNotificationSetting();
  } catch {
    // ignore - user can still allow it from system settings
  }
}

export async function cancelReminderNotifications() {
  const pending = await LocalNotifications.getPending();
  if (pending.notifications.length) {
    await LocalNotifications.cancel({
      notifications: pending.notifications.map((n) => ({ id: n.id })),
    });
  }
}

export async function syncReminderNotifications(reminders) {
  await cancelReminderNotifications();

  const now = Date.now();
  const horizon = now + HORIZON_DAYS * DAY_MS;
  const notifications = [];

  for (const r of reminders) {
    if (!r.is_active) continue;
    const base = new Date(r.remind_at).getTime();
    if (Number.isNaN(base)) continue;
    const step = r.repeat_every_days ? r.repeat_every_days * DAY_MS : null;

    let t = base;
    if (t <= now) {
      if (!step) continue; // one-time and already past: shown as overdue in the list
      t = base + Math.ceil((now - base) / step) * step;
    }

    for (let k = 0; t <= horizon && k < 30; k += 1) {
      notifications.push({
        id: notificationId(r.id, k),
        title: r.title,
        body: r.notes || "Reminder from Vaeda",
        schedule: { at: new Date(t), allowWhileIdle: true },
      });
      if (!step) break;
      t += step;
    }
  }

  if (notifications.length) {
    await LocalNotifications.schedule({ notifications });
  }
}
