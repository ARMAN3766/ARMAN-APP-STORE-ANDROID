from pathlib import Path
import sys
r=Path(sys.argv[1])
def rep(p,o,n,label):
 f=r/p;s=f.read_text()
 if o not in s: raise SystemExit(f'anchor missing: {label}')
 f.write_text(s.replace(o,n,1))
rep('app/build.gradle.kts','versionCode = 13','versionCode = 14','version code')
rep('app/build.gradle.kts','versionName = "0.9.2"','versionName = "0.9.3"','version name')
p='app/src/main/java/com/arman/appstore/ui/Theme.kt'
s=(r/p).read_text()
s=s.replace('Color(0xFFA8C7FA)','Color(0xFF9B5CFF)').replace('Color(0xFF062E6F)','Color(0xFFFFFFFF)').replace('Color(0xFF8AB4F8)','Color(0xFF43C6FF)').replace('Color(0xFF004A77)','Color(0xFF32106D)').replace('Color(0xFFC2E7FF)','Color(0xFFE9D8FF)').replace('Color(0xFF131314)','Color(0xFF070B1B)').replace('Color(0xFFE3E3E3)','Color(0xFFF5F3FF)').replace('Color(0xFF1E1F20)','Color(0xFF101833)').replace('Color(0xFF2A2B2D)','Color(0xFF1B2850)').replace('Color(0xFFC4C7C5)','Color(0xFFB8C4E8)').replace('Color(0xFF8E918F)','Color(0xFF6674A8)')
s=s.replace('else -> isSystemInDarkTheme()', 'else -> true')
(r/p).write_text(s)
p='app/src/main/java/com/arman/appstore/ui/Shell.kt'
s=(r/p).read_text()
s=s.replace('var tab by rememberSaveable { mutableIntStateOf(1) }','var tab by rememberSaveable { mutableIntStateOf(0) }',1)
s=s.replace('page == "downloads" -> DownloadManagerPage(vm, back)','page == "downloads" -> DownloadManagerPage(vm, back)\n        page == "search" -> Column(Modifier.fillMaxSize()) { PageHeader(tr("সার্চ", "Search"), back); SearchTab(vm, open) }\n        page == "more" -> MorePage(vm, { page = it }, back)',1)
old='''                NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                    NavigationBarItem(selected = tab == 0, onClick = { tab = 0 }, icon = { Icon(Icons.Filled.PlayArrow, null) }, label = { Text(tr("গেমস", "Games")) })
                    NavigationBarItem(selected = tab == 1, onClick = { tab = 1 }, icon = { Icon(Icons.Filled.Home, null) }, label = { Text(tr("অ্যাপস", "Apps")) })
                    NavigationBarItem(selected = tab == 2, onClick = { tab = 2 }, icon = { Icon(Icons.Filled.Search, null) }, label = { Text(tr("সার্চ", "Search")) })
                    if (vm.profile?.isAdmin == true) {
                        NavigationBarItem(selected = tab == 3, onClick = { tab = 3 }, icon = { Icon(Icons.Filled.Settings, null) }, label = { Text(tr("অ্যাডমিন", "Admin")) })
                    }
                }'''
new='''                NavigationBar(containerColor = MaterialTheme.colorScheme.surface) {
                    NavigationBarItem(selected = tab == 0, onClick = { tab = 0 }, icon = { Icon(Icons.Filled.Home, null) }, label = { Text(tr("হোম", "Home")) })
                    NavigationBarItem(selected = tab == 1, onClick = { tab = 1 }, icon = { Icon(Icons.Filled.PlayArrow, null) }, label = { Text(tr("অ্যাপস", "Apps")) })
                    NavigationBarItem(selected = tab == 2, onClick = { page = "updates" }, icon = { Icon(Icons.Filled.Refresh, null) }, label = { Text(tr("আপডেট", "Updates")) })
                    NavigationBarItem(selected = tab == 3, onClick = { page = "downloads" }, icon = { Icon(Icons.Filled.Download, null) }, label = { Text(tr("ডাউনলোড", "Downloads")) })
                    NavigationBarItem(selected = tab == 4, onClick = { page = "more" }, icon = { Icon(Icons.Filled.Menu, null) }, label = { Text(tr("আরও", "More")) })
                }'''
if old not in s: raise SystemExit('nav block missing')
s=s.replace(old,new,1)
old2='''                when (tab) {
                    0 -> StoreTab(vm, true, open)
                    2 -> SearchTab(vm, open)
                    3 -> if (vm.profile?.isAdmin == true) AdminHost(vm) else StoreTab(vm, false, open)
                    else -> StoreTab(vm, false, open)
                }'''
new2='''                when (tab) {
                    0 -> HomeTab(vm, onOpen = open, onSearch = { page = "search" }, onApps = { tab = 1 })
                    1 -> StoreTab(vm, false, open)
                    4 -> MorePage(vm, { page = it }, { tab = 0 })
                    else -> StoreTab(vm, false, open)
                }'''
if old2 not in s: raise SystemExit('tab content missing')
s=s.replace(old2,new2,1)
s=s.replace('''        Image(painterResource(R.drawable.ic_launcher), null, Modifier.size(38.dp))
        Spacer(Modifier.weight(1f))
        IconButton(onClick = onBell) {''','''        Image(painterResource(R.drawable.ic_launcher), null, Modifier.size(38.dp))
        Text("ARMAN APP STORE", fontWeight = FontWeight.Bold, color = MaterialTheme.colorScheme.onSurface, modifier = Modifier.padding(start = 8.dp))
        Spacer(Modifier.weight(1f))
        IconButton(onClick = onSearch) { Icon(Icons.Filled.Search, tr("সার্চ", "Search")) }
        IconButton(onClick = onBell) {''',1)
s=s.replace('''                    onBell = { page = "notifications" },
                    onAvatar = { page = if (vm.session == null) "login" else "account" }''','''                    onBell = { page = "notifications" },
                    onSearch = { page = "search" },
                    onAvatar = { page = if (vm.session == null) "login" else "account" }''',1)
s=s.replace('val back: () -> Unit = { page = "home" }','val back: () -> Unit = { page = "home"; if (tab == 4) tab = 0 }',1)
s=s.replace('private fun TopBar(vm: StoreViewModel, onBell: () -> Unit, onAvatar: () -> Unit)', 'private fun TopBar(vm: StoreViewModel, onBell: () -> Unit, onSearch: () -> Unit, onAvatar: () -> Unit)',1)
s=s.replace('import androidx.compose.material.icons.filled.Home','import androidx.compose.material.icons.filled.Home\nimport androidx.compose.material.icons.filled.Download\nimport androidx.compose.material.icons.filled.Menu\nimport androidx.compose.material.icons.filled.Refresh',1)
(r/p).write_text(s)
p='app/src/main/java/com/arman/appstore/ui/Shell.kt'
s=(r/p).read_text()
anchor='@Composable\nprivate fun SettingsPage(vm: StoreViewModel, onBack: () -> Unit) {'
more='''@Composable
private fun MorePage(vm: StoreViewModel, go: (String) -> Unit, onBack: () -> Unit) {
    val email = vm.profile?.email ?: vm.session?.email ?: tr("অতিথি ব্যবহারকারী", "Guest user")
    Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
        PageHeader(tr("আরও", "More"), onBack)
        Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(22.dp)).background(MaterialTheme.colorScheme.primaryContainer).padding(18.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.size(54.dp).clip(CircleShape).background(MaterialTheme.colorScheme.primary), contentAlignment = Alignment.Center) { Icon(Icons.Filled.Person, null, tint = MaterialTheme.colorScheme.onPrimary) }
                Spacer(Modifier.width(14.dp))
                Column { Text("ARMAN APP STORE", fontWeight = FontWeight.Bold); Text(email, fontSize = 12.sp, color = MaterialTheme.colorScheme.onSurfaceVariant) }
            }
        }
        Spacer(Modifier.height(16.dp))
        listOf(
            tr("আমার অ্যাপ", "My apps") to "myapps",
            tr("অ্যাপ আপডেট", "App updates") to "updates",
            tr("ডাউনলোড ম্যানেজার", "Download manager") to "downloads",
            tr("নোটিফিকেশন", "Notifications") to "notifications",
            tr("অ্যাকাউন্ট", "Account") to if (vm.session == null) "login" else "account",
            tr("সেটিংস", "Settings") to "settings",
            tr("অ্যাপ সুরক্ষা", "App protection") to "protect",
            tr("আপডেট ইতিহাস", "Update history") to "history"
        ).forEach { (label, route) ->
            Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(MaterialTheme.colorScheme.surface).clickable { go(route) }.padding(horizontal = 16.dp, vertical = 17.dp), verticalAlignment = Alignment.CenterVertically) {
                Text(label, Modifier.weight(1f), fontWeight = FontWeight.Medium)
                Text("›", color = MaterialTheme.colorScheme.secondary, fontSize = 24.sp)
            }
            Spacer(Modifier.height(8.dp))
        }
    }
}

'''
if anchor not in s: raise SystemExit('settings anchor missing')
s=s.replace(anchor,more+anchor,1)
(r/p).write_text(s)
p='app/src/main/java/com/arman/appstore/ui/Screens.kt'
s=(r/p).read_text()
anchor='@Composable\ninternal fun StoreTab(vm: StoreViewModel, games: Boolean, onOpen: (StoreApp) -> Unit) {'
home='''@Composable
internal fun HomeTab(vm: StoreViewModel, onOpen: (StoreApp) -> Unit, onSearch: () -> Unit, onApps: () -> Unit) {
    val apps = vm.storeApps
    val cats = apps.map { it.category }.distinct().take(4)
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(bottom = 20.dp)) {
        item {
            Column(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 10.dp).clip(RoundedCornerShape(26.dp)).background(Brush.linearGradient(listOf(Color(0xFF5517C8), Color(0xFF173EBA), Color(0xFF101A3E)))).padding(20.dp)) {
                Text("ARMAN", fontSize = 30.sp, fontWeight = FontWeight.Black, color = Color.White)
                Text("APP STORE", fontSize = 23.sp, fontWeight = FontWeight.Bold, color = Color.White)
                Text(tr("ডাউনলোড • ইনস্টল • উপভোগ", "Download • Install • Enjoy"), color = Color.White.copy(alpha = .85f), fontSize = 13.sp)
                Spacer(Modifier.height(18.dp))
                Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(28.dp)).background(Color.White.copy(alpha = .14f)).clickable(onClick = onSearch).padding(14.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(Icons.Filled.Search, null, tint = Color.White); Spacer(Modifier.width(10.dp)); Text(tr("অ্যাপ খুঁজুন...", "Search apps..."), color = Color.White)
                }
            }
        }
        item {
            Row(Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 12.dp).clip(RoundedCornerShape(20.dp)).background(Brush.linearGradient(listOf(Color(0xFF7B20D8), Color(0xFF263ED6)))).clickable(onClick = onApps).padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
                Text("♛", fontSize = 30.sp, color = Color.White); Spacer(Modifier.width(12.dp)); Column(Modifier.weight(1f)) { Text(tr("জনপ্রিয় অ্যাপস", "Featured apps"), color = Color.White, fontWeight = FontWeight.Bold); Text(tr("সেরা অ্যাপগুলো এখানে দেখুন", "Discover apps picked for you"), color = Color.White.copy(alpha = .85f), fontSize = 12.sp) }; Text("›", color = Color.White, fontSize = 28.sp)
            }
        }
        item { SectionTitle(tr("ক্যাটাগরি", "Categories")) }
        item {
            androidx.compose.foundation.lazy.LazyRow(contentPadding = PaddingValues(horizontal = 14.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                items(cats) { c ->
                    Column(Modifier.width(82.dp).clip(RoundedCornerShape(18.dp)).background(MaterialTheme.colorScheme.surface).clickable(onClick = onApps).padding(vertical = 14.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                        Text(if (c.contains("game", true)) "🎮" else if (c.contains("tool", true)) "🛠" else if (c.contains("social", true)) "👥" else "▦", fontSize = 24.sp)
                        Text(c, fontSize = 11.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    }
                }
                if (cats.isEmpty()) item { Text(tr("অ্যাপ যোগ হলে ক্যাটাগরি দেখা যাবে", "Categories appear when apps are added"), color = MaterialTheme.colorScheme.onSurfaceVariant) }
            }
        }
        item { SectionTitle(tr("জনপ্রিয় অ্যাপ", "Trending apps")) }
        if (vm.loading && apps.isEmpty()) item { Box(Modifier.fillMaxWidth().padding(30.dp), contentAlignment = Alignment.Center) { CircularProgressIndicator() } }
        if (apps.isEmpty() && !vm.loading) item { Text(tr("এখনও কোনো অ্যাপ নেই।", "No apps available yet."), modifier = Modifier.padding(16.dp), color = MaterialTheme.colorScheme.onSurfaceVariant) }
        items(apps.take(8), key = { "home-" + it.id }) { a -> AppRow(a, trailing = { InstallPill(vm, a) }) { onOpen(a) } }
        item { TextButton(onClick = onApps, modifier = Modifier.fillMaxWidth()) { Text(tr("সব অ্যাপ দেখুন", "See all apps")) } }
    }
}

'''
if anchor not in s: raise SystemExit('StoreTab anchor missing')
s=s.replace(anchor,home+anchor,1)
s=s.replace('import androidx.compose.ui.graphics.Color','import androidx.compose.ui.graphics.Color\nimport androidx.compose.ui.graphics.Brush',1)
(r/p).write_text(s)
print('Applied 0.9.3 visual redesign patch')
