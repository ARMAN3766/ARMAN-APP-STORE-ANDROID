#!/usr/bin/env python3
"""Apply the ARMAN APP STORE 0.9.2 feature update to the original Android project."""
from pathlib import Path
import sys

root = Path(sys.argv[1]).resolve()

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    source = path.read_text(encoding="utf-8")
    if old not in source:
        raise SystemExit(f"Patch anchor missing: {label} ({path})")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

# Preserve applicationId and bundled debug.keystore; only raise version.
replace_once(root / "app/build.gradle.kts", 'versionCode = 12', 'versionCode = 13', 'version code')
replace_once(root / "app/build.gradle.kts", 'versionName = "0.9.1"', 'versionName = "0.9.2"', 'version name')

replace_once(root / "app/src/main/java/com/arman/appstore/ui/Shell.kt", 'selected != null -> DetailScreen(vm, selected) { selectedId = null }', 'selected != null -> DetailScreen(vm, selected, onBack = { selectedId = null }, onOpen = { selectedId = it.id })', 'detail navigation')
replace_once(root / "app/src/main/java/com/arman/appstore/ui/Screens.kt", 'fun DetailScreen(vm: StoreViewModel, app: StoreApp, onBack: () -> Unit) {', 'fun DetailScreen(vm: StoreViewModel, app: StoreApp, onBack: () -> Unit, onOpen: (StoreApp) -> Unit) {', 'detail screen callback')
replace_once(root / "app/src/main/java/com/arman/appstore/ui/Screens.kt", '''        if (!v?.changelog.isNullOrBlank()) {
            SectionTitle(tr("নতুন কী আছে", "What's new"))
            Text(v?.changelog ?: "", modifier = Modifier.padding(horizontal = 20.dp))
        }
        Spacer(Modifier.height(32.dp))''', '''        if (!v?.changelog.isNullOrBlank()) {
            SectionTitle(tr("নতুন কী আছে", "What's new"))
            Text(v?.changelog ?: "", modifier = Modifier.padding(horizontal = 20.dp))
        }
        val similarApps = vm.storeApps
            .filter { it.id != app.id && it.category.equals(app.category, ignoreCase = true) }
            .take(5)
        if (similarApps.isNotEmpty()) {
            SectionTitle(tr("এ ধরনের আরও অ্যাপ", "Similar apps"))
            similarApps.forEach { similar ->
                AppRow(similar, trailing = { InstallPill(vm, similar) }) { onOpen(similar) }
            }
        }
        Spacer(Modifier.height(32.dp))''', 'similar apps section')

replace_once(root / "app/src/main/java/com/arman/appstore/ui/DownloadScreens.kt", '''        Row(verticalAlignment = Alignment.CenterVertically) {
            TaskIcon(t, 52.dp)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(t.appName, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text("v" + t.versionName + "  •  " + stateText(t.state), fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            Box(Modifier.size(56.dp), contentAlignment = Alignment.Center) {
                when (t.state) {
                    TaskState.INSTALLING -> CircularProgressIndicator(Modifier.size(56.dp), strokeWidth = 5.dp)
                    TaskState.DONE -> Text("✓", fontSize = 26.sp, color = MaterialTheme.colorScheme.primary)
                    TaskState.FAILED, TaskState.CANCELLED -> Text("!", fontSize = 26.sp, color = MaterialTheme.colorScheme.error)
                    else -> {
                        CircularProgressIndicator(
                            progress = anim, modifier = Modifier.size(56.dp), strokeWidth = 5.dp,
                            trackColor = MaterialTheme.colorScheme.surfaceVariant
                        )
                        Text("$pct%", fontSize = 12.sp, fontWeight = FontWeight.Medium)
                    }
                }
            }
        }
        if (downloading) {
            LinearProgressIndicator(progress = anim, modifier = Modifier.fillMaxWidth().padding(top = 12.dp))
            Text(
                mb(t.bytes) + " / " + (if (t.total > 0) mb(t.total) else "—") +
                    (if (t.state == TaskState.DOWNLOADING && t.speed > 0) "  •  " + mb(t.speed) + "/s" else ""),
                fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant, modifier = Modifier.padding(top = 6.dp)
            )
        }''', '''        Row(verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(64.dp), contentAlignment = Alignment.Center) {
                when (t.state) {
                    TaskState.INSTALLING -> CircularProgressIndicator(Modifier.fillMaxSize(), strokeWidth = 4.dp)
                    TaskState.DONE -> CircularProgressIndicator(progress = 1f, modifier = Modifier.fillMaxSize(), strokeWidth = 4.dp)
                    TaskState.FAILED, TaskState.CANCELLED -> CircularProgressIndicator(progress = 1f, modifier = Modifier.fillMaxSize(), strokeWidth = 4.dp, color = MaterialTheme.colorScheme.error)
                    else -> CircularProgressIndicator(progress = anim, modifier = Modifier.fillMaxSize(), strokeWidth = 4.dp, trackColor = MaterialTheme.colorScheme.surfaceVariant)
                }
                TaskIcon(t, 42.dp)
            }
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(t.appName, fontWeight = FontWeight.SemiBold, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text("v" + t.versionName + "  •  " + stateText(t.state), fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (downloading) {
                    Text(
                        "$pct%  •  " + mb(t.bytes) + " / " + (if (t.total > 0) mb(t.total) else "—") +
                            (if (t.state == TaskState.DOWNLOADING && t.speed > 0) "  •  " + mb(t.speed) + "/s" else ""),
                        fontSize = 12.sp, color = MaterialTheme.colorScheme.secondary, modifier = Modifier.padding(top = 4.dp)
                    )
                }
                if (t.state == TaskState.DONE) Text("✓ " + tr("সম্পন্ন", "Completed"), fontSize = 12.sp, color = MaterialTheme.colorScheme.primary)
                if (t.state == TaskState.FAILED || t.state == TaskState.CANCELLED) Text("! " + stateText(t.state), fontSize = 12.sp, color = MaterialTheme.colorScheme.error)
            }
        }''', 'circular progress around app icon')
print(f"Patched Android project: {root}")
