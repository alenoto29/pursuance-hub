import path from "node:path";
import { fileURLToPath } from "node:url";
export const APP_ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
export const REPO_ROOT = path.resolve(APP_ROOT, "..");
export const SESSIONS_DIR = process.env.PRODUCT_ROOM_SESSIONS
  ? path.resolve(process.env.PRODUCT_ROOM_SESSIONS) : path.join(REPO_ROOT, "sessions");

