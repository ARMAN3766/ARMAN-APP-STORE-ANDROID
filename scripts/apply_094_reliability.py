from pathlib import Path
import sys
r = Path(sys.argv[1])
p = r / "app/src/main/java/com/arman/appstore/data/DownloadCenter.kt"
s = p.read_text()
s = s.replace("import java.io.File", "import java.io.File\nimport org.json.JSONArray\nimport org.json.JSONObject", 1)
old = "    fun init(ctx: Context) { app = ctx.applicationContext }"
new = """    fun init(ctx: Context) {
        app = ctx.applicationContext
        restoreTasks()
    }

    private fun taskPrefs() = app.getSharedPreferences("arman_download_tasks_v2", Context.MODE_PRIVATE)

    private fun persistTasks() {
        if (!::app.isInitialized) return
        val array = JSONArray()
        tasks.forEach { t ->
            array.put(JSONObject().put("appId", t.appId).put("appName", t.appName)
                .put("iconUrl", t.iconUrl ?: JSONObject.NULL).put("packageName", t.packageName)
                .put("versionName", t.versionName).put("url", t.url).put("fileName", t.fileName)
                .put("isUpdate", t.isUpdate).put("state", t.state.name).put("bytes", t.bytes)
                .put("total", t.total).put("downloadId", t.downloadId).put("filePath", t.filePath ?: JSONObject.NULL)
                .put("error", t.error ?: JSONObject.NULL).put("verifiedPkg", t.verifiedPkg))
        }
        taskPrefs().edit().putString("tasks", array.toString()).apply()
    }

    private fun restoreTasks() {
        if (tasks.isNotEmpty()) return
        val raw = taskPrefs().getString("tasks", null) ?: return
        try {
            val array = JSONArray(raw)
            val dm = app.getSystemService(DownloadManager::class.java)
            for (i in 0 until array.length()) {
                val o = array.getJSONObject(i)
                val t = DlTask(o.getString("appId"), o.getString("appName"),
                    o.optString("iconUrl").takeIf { it != "null" && it.isNotBlank() },
                    o.optString("packageName"), o.optString("versionName"), o.getString("url"),
                    o.getString("fileName"), o.optBoolean("isUpdate"))
                t.bytes = o.optLong("bytes")
                t.total = o.optLong("total")
                t.downloadId = o.optLong("downloadId", -1L)
                t.filePath = o.optString("filePath").takeIf { it != "null" && it.isNotBlank() }
                t.error = o.optString("error").takeIf { it != "null" && it.isNotBlank() }
                t.verifiedPkg = o.optString("verifiedPkg")
                val saved = runCatching { TaskState.valueOf(o.optString("state", "FAILED")) }.getOrDefault(TaskState.FAILED)
                t.state = when (saved) {
                    TaskState.DOWNLOADING -> {
                        var recovered = TaskState.FAILED
                        if (t.downloadId > 0) {
                            dm.query(DownloadManager.Query().setFilterById(t.downloadId))?.use { c ->
                                if (c.moveToFirst()) {
                                    val status = c.getInt(c.getColumnIndexOrThrow(DownloadManager.COLUMN_STATUS))
                                    t.bytes = c.getLong(c.getColumnIndexOrThrow(DownloadManager.COLUMN_BYTES_DOWNLOADED_SO_FAR))
                                    t.total = c.getLong(c.getColumnIndexOrThrow(DownloadManager.COLUMN_TOTAL_SIZE_BYTES)).coerceAtLeast(0L)
                                    recovered = when (status) {
                                        DownloadManager.STATUS_RUNNING, DownloadManager.STATUS_PENDING, DownloadManager.STATUS_PAUSED -> TaskState.DOWNLOADING
                                        DownloadManager.STATUS_SUCCESSFUL -> {
                                            val local = c.getString(c.getColumnIndexOrThrow(DownloadManager.COLUMN_LOCAL_URI))
                                            t.filePath = local?.let { Uri.parse(it).path }
                                            TaskState.READY
                                        }
                                        else -> TaskState.FAILED
                                    }
                                }
                            }
                        }
                        recovered
                    }
                    TaskState.INSTALLING -> if (t.filePath?.let { File(it).exists() } == true) TaskState.READY else TaskState.FAILED
                    TaskState.PENDING -> TaskState.PENDING
                    TaskState.READY -> if (t.filePath?.let { File(it).exists() } == true) TaskState.READY else TaskState.FAILED
                    else -> saved
                }
                if (t.state == TaskState.FAILED && t.error == null) t.error = "interrupted"
                tasks.add(t)
            }
            persistTasks()
            if (tasks.any { it.state == TaskState.DOWNLOADING }) ensurePoller()
            pump()
        } catch (_: Exception) {
            taskPrefs().edit().remove("tasks").apply()
        }
    }"""
if old not in s: raise SystemExit("init anchor missing")
s = s.replace(old, new, 1)
s = s.replace("        tasks.add(0, t)\n        pump()", "        tasks.add(0, t)\n        persistTasks()\n        pump()", 1)
s = s.replace("        t.reset()\n        pump()", "        t.reset()\n        persistTasks()\n        pump()", 1)
s = s.replace("            t.lastTime = 0L\n        } catch", "            t.lastTime = 0L\n            persistTasks()\n        } catch", 1)
s = s.replace("        pump()\n    }\n\n    /** Called by DownloadReceiver", "        persistTasks()\n        pump()\n    }\n\n    /** Called by DownloadReceiver", 1)
s = s.replace("        pump()\n        return true\n    }\n\n    private fun installNext()", "        persistTasks()\n        pump()\n        return true\n    }\n\n    private fun installNext()", 1)
s = s.replace("        pump()\n    }\n\n    fun retry(t: DlTask)", "        persistTasks()\n        pump()\n    }\n\n    fun retry(t: DlTask)", 1) if "fun retry(t: DlTask)" in s else s
s = s.replace("        onChanged?.invoke()\n        if (::app.isInitialized) installNext()", "        persistTasks()\n        onChanged?.invoke()\n        if (::app.isInitialized) installNext()", 1)
s = s.replace("        pump()\n    }\n\n    fun clearFinished()", "        persistTasks()\n        pump()\n    }\n\n    fun clearFinished()", 1)
s = s.replace("        tasks.removeAll { !it.state.busy() }", "        tasks.removeAll { !it.state.busy() }\n        persistTasks()", 1)
# Save after each polling pass, including status transitions and byte counters.
s = s.replace("        pump()\n    }\n\n    /** Called by DownloadReceiver", "        persistTasks()\n        pump()\n    }\n\n    /** Called by DownloadReceiver", 1)
# Do not lose READY APK on install handoff failure; state is persisted after every result.
p.write_text(s)
print("Applied persistent download-task recovery patch")

from pathlib import Path
import sys
r = Path(sys.argv[1])
# Patch task persistence and reconciliation.
p = r / "app/src/main/java/com/arman/appstore/data/DownloadCenter.kt"
s = p.read_text()
# Keep the persisted task snapshot current after state transitions in poll().
needle = "        pump()\n    }\n\n    /** Called by DownloadReceiver"
if needle in s:
    s = s.replace(needle, "        persistTasks()\n        pump()\n    }\n\n    /** Called by DownloadReceiver", 1)
p.write_text(s)

# Preserve an APK in the install queue if Android refuses to start the installer.
p = r / "app/src/main/java/com/arman/appstore/data/Downloads.kt"
s = p.read_text()
old = """        s.remove(p)
        save(ctx, s)
        val v = PackageTools.verifyApk(ctx, File(p), null)
        if (!v.ok) { File(p).delete(); return false }
        return try { Installer.install(ctx, File(p), v.pkg); true } catch (e: Exception) { false }"""
new = """        val file = File(p)
        val v = PackageTools.verifyApk(ctx, file, null)
        if (!v.ok) {
            file.delete()
            s.remove(p)
            save(ctx, s)
            return false
        }
        return try {
            Installer.install(ctx, file, v.pkg)
            s.remove(p)
            save(ctx, s)
            true
        } catch (e: Exception) {
            // Keep the verified APK queued so the user can retry from the app.
            false
        }"""
if old not in s: raise SystemExit("InstallQueue anchor missing")
p.write_text(s.replace(old, new, 1))

# Bump the app version without changing its application ID or signing setup.
p = r / "app/build.gradle.kts"
s = p.read_text()
if "versionCode = 14" not in s or 'versionName = "0.9.3"' not in s:
    raise SystemExit("Expected 0.9.3 version anchors missing")
s = s.replace("versionCode = 14", "versionCode = 15", 1)
s = s.replace('versionName = "0.9.3"', 'versionName = "0.9.4"', 1)
p.write_text(s)
print("Applied v0.9.4 download recovery, install-queue safety, and version patch")
