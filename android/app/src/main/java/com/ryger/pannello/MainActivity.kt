/*
 * RYGER NEXUS MOBILE — RYGER-93 | A Starkmaker Project
 * Copyright (C) 2026 Starkmaker (RYGER-93)
 * SPDX-License-Identifier: GPL-3.0-only
 *
 * This program is free software: you can redistribute it and/or modify it under the terms of the
 * GNU General Public License version 3. It is distributed WITHOUT ANY WARRANTY; without even the
 * implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the LICENSE file.
 */
package com.ryger.pannello

import android.app.Activity
import android.app.ActivityManager
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.graphics.Color
import android.net.ConnectivityManager
import android.net.NetworkCapabilities
import android.net.wifi.WifiManager
import android.os.BatteryManager
import android.os.Build
import android.os.Bundle
import android.os.Environment
import android.os.Handler
import android.os.Looper
import android.os.PowerManager
import android.os.SystemClock
import android.os.StatFs
import android.view.View
import android.view.WindowManager
import android.webkit.JavascriptInterface
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebView
import android.webkit.WebViewClient
import org.json.JSONArray
import org.json.JSONObject
import java.net.DatagramPacket
import java.net.DatagramSocket
import java.net.HttpURLConnection
import java.net.Inet4Address
import java.net.InetAddress
import java.net.InetSocketAddress
import java.net.NetworkInterface
import java.net.Socket
import java.net.URL
import java.net.URLEncoder
import java.util.concurrent.Executors
import java.util.concurrent.TimeUnit
import kotlin.concurrent.thread

/**
 * RYGER NEXUS MOBILE (Android).
 * Schermata di collegamento locale (assets/connect.html) + pannello servito dal programma sul PC.
 * Trova il computer da solo: USB (127.0.0.1), indirizzi salvati, ricerca UDP e scansione della rete.
 * Nessun servizio esterno, nessuna telemetria.
 */
class MainActivity : Activity() {
    private lateinit var web: WebView
    private val ui = Handler(Looper.getMainLooper())
    private val prefs by lazy { getSharedPreferences("p", Context.MODE_PRIVATE) }

    @Volatile private var gen = 0
    @Volatile private var mode = "connect" // "connect" = schermata di collegamento, "panel" = pannello del PC
    @Volatile private var autoOpen = true
    @Volatile private var forceDiscovery = false
    private var pageReady = false
    private val discovered = java.util.Collections.synchronizedSet(linkedSetOf<String>())

    private companion object {
        const val DEFAULT_PORT = 38765 // 8765 è la porta di PhoneBox: porta propria per non confondersi con lui
        const val DISC_PORT = 38766
    }

    /** Porta salvata; il vecchio valore 8765 (PhoneBox) viene sostituito da quello nuovo. */
    private fun savedPort(): Int {
        val p = prefs.getInt("port", DEFAULT_PORT)
        return if (p == 8765) DEFAULT_PORT else p
    }

    private class Probe(val code: Int, val name: String, val detail: String)

    // ------------------------------------------------------------------ ciclo di vita
    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        window.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE)
        applyKeepOn()
        web = WebView(this)
        web.setBackgroundColor(Color.parseColor("#07060f"))
        setContentView(web)
        web.settings.javaScriptEnabled = true
        web.settings.domStorageEnabled = true
        web.isFocusable = true
        web.isFocusableInTouchMode = true
        web.webChromeClient = WebChromeClient()
        web.addJavascriptInterface(Bridge(), "Android")
        web.webViewClient = object : WebViewClient() {
            override fun onPageFinished(view: WebView?, url: String?) {
                if (url != null && url.startsWith("file:///android_asset/connect.html")) {
                    pageReady = true
                    startConnect()
                }
            }

            /** Il motore web ha smesso di funzionare (succede con poca memoria su tablet datati): senza questo
             *  l'intera app si chiudeva e ripartiva. Ora si ricrea la schermata e il pannello si ricollega. */
            override fun onRenderProcessGone(view: WebView?, detail: android.webkit.RenderProcessGoneDetail?): Boolean {
                ui.post { recreate() }
                return true
            }

            override fun onReceivedError(view: WebView?, request: WebResourceRequest?, error: WebResourceError?) {
                // se il pannello non si carica torno alla schermata di collegamento
                if (request != null && request.isForMainFrame && mode == "panel") {
                    ui.post { showConnect(true) }
                }
            }
        }
        saveFromIntent(intent)
        showConnect(true)
    }

    override fun onNewIntent(i: Intent) {
        super.onNewIntent(i)
        setIntent(i)
        saveFromIntent(i)
        showConnect(true)
    }

    override fun onStart() {
        super.onStart()
        if (mode == "connect" && pageReady) startConnect()
    }

    override fun onStop() {
        if (mode == "connect") gen++ // non cercare in background
        super.onStop()
    }

    override fun onResume() {
        super.onResume()
        web.onResume()
    }

    override fun onPause() {
        web.onPause()
        super.onPause()
    }

    override fun onDestroy() {
        gen++
        super.onDestroy()
    }

    override fun onWindowFocusChanged(hasFocus: Boolean) {
        super.onWindowFocusChanged(hasFocus)
        if (hasFocus && mode == "panel") hideBars()
    }

    @Suppress("DEPRECATION")
    override fun onBackPressed() {
        if (mode == "panel") {
            // Prima lascia che il pannello gestisca «Indietro» (chiude finestre, esce da «solo visualizzazione»,
            // termina la modifica). Solo se non c'è nulla da chiudere si torna alla schermata di collegamento.
            val js = "(function(){try{return window.onBackKey?window.onBackKey():false}catch(e){return false}})()"
            web.evaluateJavascript(js) { r ->
                if (r != "true") showConnect(false)
            }
        } else {
            super.onBackPressed()
        }
    }

    @Suppress("DEPRECATION")
    private fun appVersion(): String {
        return try {
            packageManager.getPackageInfo(packageName, 0).versionName ?: "?"
        } catch (e: Exception) {
            "?"
        }
    }

    // ------------------------------------------------------------------ schermate
    @Suppress("DEPRECATION")
    private fun hideBars() {
        if (!prefs.getBoolean("full", true)) {
            // visualizzazione normale (come prima)
            window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_FULLSCREEN or
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE
            setCutout(false)
            return
        }
        // schermo intero vero: il pannello si disegna anche sotto le barre di sistema e ai lati della fotocamera.
        // (Con LAYOUT_STABLE da solo restava uno spazio vuoto in alto, grande quanto la barra di stato.)
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_FULLSCREEN or
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION or View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY or
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE or View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN or
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
        window.statusBarColor = Color.TRANSPARENT
        window.navigationBarColor = Color.TRANSPARENT
        setCutout(true)
    }

    /** Su telefoni con notch / fori della fotocamera: usa tutto il display (API 28+), altrimenti non fa nulla. */
    private fun setCutout(on: Boolean) {
        if (android.os.Build.VERSION.SDK_INT >= 28) {
            val lp = window.attributes
            lp.layoutInDisplayCutoutMode = when {
                !on -> WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_DEFAULT
                android.os.Build.VERSION.SDK_INT >= 30 -> WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS
                else -> WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES
            }
            window.attributes = lp
        }
    }

    @Suppress("DEPRECATION")
    private fun showBars() {
        // nella schermata di collegamento le barre restano visibili: la tastiera funziona sempre
        window.decorView.systemUiVisibility = View.SYSTEM_UI_FLAG_VISIBLE
        setCutout(false)
        window.statusBarColor = Color.parseColor("#07060f")
        window.navigationBarColor = Color.parseColor("#07060f")
    }

    private fun applyKeepOn() {
        if (prefs.getBoolean("keep", true)) {
            window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        } else {
            window.clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        }
    }

    private fun showConnect(auto: Boolean) {
        gen++
        mode = "connect"
        autoOpen = auto
        pageReady = false
        showBars()
        web.loadUrl("file:///android_asset/connect.html")
    }

    private fun loadPanel(addr: String) {
        val token = (prefs.getString("token", "") ?: "").trim()
        gen++ // ferma la ricerca
        mode = "panel"
        hideBars()
        web.loadUrl("http://" + addr + "/?t=" + URLEncoder.encode(token, "UTF-8"))
    }

    private fun saveFromIntent(i: Intent?) {
        if (i == null) return
        val e = prefs.edit()
        val t = i.getStringExtra("token")
        if (t != null) e.putString("token", t)
        val r = i.getStringExtra("remote")
        if (r != null) e.putString("remote", r)
        if (i.hasExtra("port")) e.putInt("port", i.getIntExtra("port", DEFAULT_PORT))
        e.apply()
    }

    private fun showCode(raw: String): String {
        val n = raw.filter { it.isLetterOrDigit() }.uppercase()
        return if (n.length == 8) n.substring(0, 4) + "-" + n.substring(4) else raw
    }

    // ------------------------------------------------------------------ messaggi verso la pagina
    private fun push(o: JSONObject) {
        val js = "window.onNative&&window.onNative(" + JSONObject.quote(o.toString()) + ")"
        ui.post { if (mode == "connect") web.evaluateJavascript(js, null) }
    }

    private fun pushLog(addr: String, ok: Boolean, msg: String) {
        val o = JSONObject()
        o.put("t", "log")
        o.put("addr", addr)
        o.put("ok", ok)
        o.put("msg", msg)
        push(o)
    }

    private fun stateJson(s: String, msg: String, addr: String, name: String, net: JSONObject): JSONObject {
        val o = JSONObject()
        o.put("t", "state")
        o.put("s", s)
        o.put("msg", msg)
        o.put("addr", addr)
        o.put("name", name)
        o.put("net", net)
        o.put("auto", autoOpen && prefs.getBoolean("auto", true))
        return o
    }

    // ------------------------------------------------------------------ rete
    private fun localIps(): List<String> {
        val out = mutableListOf<String>()
        try {
            val en = NetworkInterface.getNetworkInterfaces()
            while (en != null && en.hasMoreElements()) {
                val ni = en.nextElement()
                if (!ni.isUp || ni.isLoopback) continue
                val ad = ni.inetAddresses
                while (ad.hasMoreElements()) {
                    val a = ad.nextElement()
                    if (a is Inet4Address && !a.isLoopbackAddress) {
                        val h = a.hostAddress
                        if (h != null) out.add(h)
                    }
                }
            }
        } catch (e: Exception) {
        }
        return out
    }

    @Suppress("DEPRECATION")
    private fun netInfo(): JSONObject {
        val o = JSONObject()
        var type = "Offline"
        try {
            val cm = getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
            val n = cm.activeNetwork
            val caps = if (n != null) cm.getNetworkCapabilities(n) else null
            if (caps != null) {
                type = if (caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)) "Wi-Fi"
                else if (caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET)) "Ethernet"
                else if (caps.hasTransport(NetworkCapabilities.TRANSPORT_CELLULAR)) "Mobile"
                else "Rete"
            }
        } catch (e: Exception) {
        }
        o.put("type", type)
        if (type == "Wi-Fi") {
            try {
                val wm = applicationContext.getSystemService(Context.WIFI_SERVICE) as WifiManager
                val wi = wm.connectionInfo
                if (wi != null && wi.rssi > -127) {
                    o.put("rssi", wi.rssi)
                    if (wi.linkSpeed > 0) o.put("speed", wi.linkSpeed)
                }
            } catch (e: Exception) {
            }
        }
        val ips = JSONArray()
        for (ip in localIps()) ips.put(ip)
        o.put("ips", ips)
        return o
    }

    private fun readDeviceInfo(): String {
        val o = JSONObject()
        o.put("bat", 0)
        o.put("chg", false)
        try {
            val i = registerReceiver(null, IntentFilter(Intent.ACTION_BATTERY_CHANGED))
            if (i != null) {
                val lvl = i.getIntExtra(BatteryManager.EXTRA_LEVEL, -1)
                val sc = i.getIntExtra(BatteryManager.EXTRA_SCALE, 100)
                val st = i.getIntExtra(BatteryManager.EXTRA_STATUS, -1)
                if (lvl >= 0 && sc > 0) o.put("bat", lvl * 100 / sc)
                o.put("chg", st == BatteryManager.BATTERY_STATUS_CHARGING || st == BatteryManager.BATTERY_STATUS_FULL)
                val tmp = i.getIntExtra(BatteryManager.EXTRA_TEMPERATURE, Int.MIN_VALUE)
                if (tmp != Int.MIN_VALUE) o.put("temp", tmp / 10.0)
                val vol = i.getIntExtra(BatteryManager.EXTRA_VOLTAGE, -1)
                if (vol > 0) o.put("volt", vol / 1000.0)
                val pl = i.getIntExtra(BatteryManager.EXTRA_PLUGGED, 0)
                val plug = if ((pl and BatteryManager.BATTERY_PLUGGED_AC) != 0) "Rete elettrica"
                else if ((pl and BatteryManager.BATTERY_PLUGGED_USB) != 0) "USB"
                else if ((pl and BatteryManager.BATTERY_PLUGGED_WIRELESS) != 0) "Wireless"
                else ""
                o.put("plug", plug)
                o.put("health", i.getIntExtra(BatteryManager.EXTRA_HEALTH, 0))
            }
        } catch (e: Exception) {
        }
        val n = netInfo()
        o.put("net", n.optString("type", "Offline"))
        if (n.has("rssi")) o.put("rssi", n.getInt("rssi"))
        if (n.has("speed")) o.put("speed", n.getInt("speed"))
        o.put("ips", n.getJSONArray("ips"))
        try {
            val sf = StatFs(Environment.getDataDirectory().path)
            val gb = 1024.0 * 1024.0 * 1024.0
            o.put("free", Math.round(sf.availableBytes / gb * 10.0) / 10.0)
            o.put("tot", Math.round(sf.totalBytes / gb))
        } catch (e: Exception) {
        }
        try {
            val am = getSystemService(Context.ACTIVITY_SERVICE) as ActivityManager
            val mi = ActivityManager.MemoryInfo()
            am.getMemoryInfo(mi)
            val g = 1024.0 * 1024.0 * 1024.0
            o.put("ramF", Math.round(mi.availMem / g * 10.0) / 10.0)
            o.put("ramT", Math.round(mi.totalMem / g * 10.0) / 10.0)
        } catch (e: Exception) {
        }
        try {
            val pm = getSystemService(Context.POWER_SERVICE) as PowerManager
            o.put("psm", pm.isPowerSaveMode)
            if (Build.VERSION.SDK_INT >= 29) o.put("therm", pm.currentThermalStatus)
        } catch (e: Exception) {
        }
        try {
            o.put("up", SystemClock.elapsedRealtime() / 1000)
        } catch (e: Exception) {
        }
        try {
            // temperatura del processore: su molti telefoni Android non la rende leggibile alle app
            val zones = java.io.File("/sys/class/thermal").listFiles()
            if (zones != null) {
                for (z in zones) {
                    if (!z.name.startsWith("thermal_zone")) continue
                    val ty = java.io.File(z, "type").readText().trim().lowercase()
                    if (ty.contains("cpu") || ty.contains("soc") || ty.contains("tsens")) {
                        val v = java.io.File(z, "temp").readText().trim().toDoubleOrNull()
                        if (v != null) {
                            o.put("cpuT", if (v > 1000) v / 1000.0 else v)
                            break
                        }
                    }
                }
            }
        } catch (e: Exception) {
        }
        o.put("model", Build.MANUFACTURER + " " + Build.MODEL)
        o.put("os", Build.VERSION.RELEASE)
        o.put("app", appVersion())
        return o.toString()
    }

    // ------------------------------------------------------------------ ricerca del computer
    private fun candidates(port: Int): List<String> {
        val c = LinkedHashSet<String>()
        c.add("127.0.0.1:" + port) // cavo USB (adb reverse)
        val rem = prefs.getString("remote", "") ?: ""
        for (r in rem.split(",", ";", " ")) {
            val t = r.trim()
            if (t.isNotEmpty() && !t.endsWith(":8765")) c.add(if (t.contains(":")) t else t + ":" + port)
        }
        val last = prefs.getString("last", "") ?: ""
        if (last.isNotEmpty() && !last.endsWith(":8765")) c.add(last)  // 8765 = vecchia porta (ora di PhoneBox)
        synchronized(discovered) { c.addAll(discovered) }
        return c.toList()
    }

    /** 1 = raggiungibile e autorizzato, 0 = raggiungibile ma codice errato, -1 = non raggiungibile */
    private fun probe(addr: String, token: String): Probe {
        var c: HttpURLConnection? = null
        return try {
            val conn = URL("http://" + addr + "/api/ping").openConnection() as HttpURLConnection
            c = conn
            conn.connectTimeout = 1500
            conn.readTimeout = 1500
            conn.setRequestProperty("X-Token", token)
            val body = conn.inputStream.bufferedReader().readText()
            val j = JSONObject(body)
            val name = j.optString("name", "")
            if (j.optString("app", "") != "RYGER-NEXUS")
                Probe(-1, "", "su questa porta risponde un altro programma (non RYGER NEXUS)")
            else if (j.optBoolean("auth", false)) Probe(1, name, "OK")
            else Probe(0, name, "il PC risponde ma il codice non è corretto")
        } catch (e: java.net.SocketTimeoutException) {
            Probe(-1, "", "nessuna risposta (timeout): firewall del PC o rete diversa")
        } catch (e: java.net.ConnectException) {
            Probe(-1, "", "connessione rifiutata o rete non raggiungibile")
        } catch (e: Exception) {
            Probe(-1, "", "errore: " + (e.message ?: e.javaClass.simpleName))
        } finally {
            try {
                c?.disconnect()
            } catch (e: Exception) {
            }
        }
    }

    /** Il PC risponde a «PCST?» sulla porta UDP 38766. */
    private fun discoverUdp(my: Int): List<String> {
        val found = LinkedHashSet<String>()
        var s: DatagramSocket? = null
        try {
            val sock = DatagramSocket()
            s = sock
            sock.broadcast = true
            sock.soTimeout = 600
            val msg = "PCST?".toByteArray()
            val targets = LinkedHashSet<String>()
            targets.add("255.255.255.255")
            for (ip in localIps()) {
                val p = ip.split(".")
                if (p.size == 4) targets.add(p[0] + "." + p[1] + "." + p[2] + ".255")
            }
            for (t in targets) {
                try {
                    sock.send(DatagramPacket(msg, msg.size, InetAddress.getByName(t), DISC_PORT))
                } catch (e: Exception) {
                }
            }
            val end = System.currentTimeMillis() + 1600
            val buf = ByteArray(1024)
            while (System.currentTimeMillis() < end && my == gen) {
                try {
                    val pk = DatagramPacket(buf, buf.size)
                    sock.receive(pk)
                    val j = JSONObject(String(pk.data, 0, pk.length))
                    if (j.optString("app") == "PCST") {
                        found.add(pk.address.hostAddress + ":" + j.optInt("port", DEFAULT_PORT))
                    }
                } catch (e: java.net.SocketTimeoutException) {
                } catch (e: Exception) {
                }
            }
        } catch (e: Exception) {
        } finally {
            try {
                s?.close()
            } catch (e: Exception) {
            }
        }
        return found.toList()
    }

    /** Se la ricerca UDP non basta (alcuni router la bloccano): prova tutta la rete /24 sulla porta del programma. */
    private fun scanSubnet(my: Int, port: Int): List<String> {
        val found = java.util.Collections.synchronizedList(mutableListOf<String>())
        val bases = LinkedHashSet<String>()
        for (ip in localIps()) {
            val p = ip.split(".")
            if (p.size == 4) bases.add(p[0] + "." + p[1] + "." + p[2])
        }
        val pool = Executors.newFixedThreadPool(48)
        for (base in bases) {
            for (i in 1..254) {
                val host = base + "." + i
                pool.execute {
                    if (my == gen) {
                        try {
                            val sock = Socket()
                            sock.connect(InetSocketAddress(host, port), 350)
                            sock.close()
                            found.add(host + ":" + port)
                        } catch (e: Exception) {
                        }
                    }
                }
            }
        }
        pool.shutdown()
        try {
            pool.awaitTermination(12, TimeUnit.SECONDS)
        } catch (e: Exception) {
        }
        pool.shutdownNow()
        return found.toList()
    }

    private fun foundPc(my: Int, addr: String, name: String, net: JSONObject) {
        if (my != gen) return
        prefs.edit().putString("last", addr).apply()
        push(stateJson("found", "Computer trovato", addr, name, net))
    }

    private fun startConnect() {
        val my = ++gen
        val token = (prefs.getString("token", "") ?: "").trim()
        val port = savedPort()
        thread {
            var pass = 0
            while (my == gen) {
                pass++
                val net = netInfo()
                val list = candidates(port)
                var wrongAddr = ""
                var wrongName = ""
                push(stateJson("searching", "Cerco il computer…", "", "", net))
                for (c in list) {
                    if (my != gen) return@thread
                    val r = probe(c, token)
                    if (r.code == 1) {
                        foundPc(my, c, r.name, net)
                        return@thread
                    }
                    if (!(c.startsWith("127.0.0.1") && r.code == -1)) pushLog(c, false, r.detail)
                    if (r.code == 0) {
                        wrongAddr = c
                        wrongName = r.name
                    }
                }
                if (my != gen) return@thread
                if (pass == 1 || pass % 5 == 0 || forceDiscovery) {
                    forceDiscovery = false
                    push(stateJson("discovering", "Cerco il PC in rete…", "", "", net))
                    val extra = LinkedHashSet<String>()
                    extra.addAll(discoverUdp(my))
                    if (extra.isEmpty() && net.optString("type") != "Offline") extra.addAll(scanSubnet(my, port))
                    for (x in extra) {
                        if (my != gen) return@thread
                        discovered.add(x)
                        if (list.contains(x)) continue
                        val r = probe(x, token)
                        pushLog(x, r.code == 1, if (r.code == 1) "trovato" else r.detail)
                        if (r.code == 1) {
                            foundPc(my, x, r.name, net)
                            return@thread
                        }
                        if (r.code == 0) {
                            wrongAddr = x
                            wrongName = r.name
                        }
                    }
                }
                if (my != gen) return@thread
                if (wrongAddr.isNotEmpty()) {
                    push(stateJson("wrongcode", "", wrongAddr, wrongName, net))
                } else {
                    val t = net.optString("type")
                    val hint = if (t == "Offline") "Il dispositivo non è collegato a nessuna rete. Collega il Wi-Fi oppure il cavo USB."
                    else if (t == "Mobile") "Stai usando i dati mobili: collegati allo stesso Wi-Fi del PC."
                    else "Nessuna risposta dalla rete. Sul PC controlla «Consenti Wi-Fi» e premi «Sblocca firewall». Riprovo ogni pochi secondi."
                    push(stateJson("notfound", hint, "", "", net))
                }
                var w = 0
                while (w < 30 && my == gen) {
                    Thread.sleep(100)
                    w++
                }
            }
        }
    }

    // ------------------------------------------------------------------ ponte JavaScript
    inner class Bridge {
        @JavascriptInterface
        fun getConfig(): String {
            val o = JSONObject()
            o.put("token", showCode(prefs.getString("token", "") ?: ""))
            o.put("remote", prefs.getString("remote", "") ?: "")
            o.put("port", savedPort())
            o.put("auto", prefs.getBoolean("auto", true))
            o.put("keep", prefs.getBoolean("keep", true))
            o.put("theme", prefs.getString("theme", "dark") ?: "dark")
            o.put("ver", appVersion())
            o.put("app", "RYGER NEXUS MOBILE")
            o.put("net", netInfo())
            return o.toString()
        }

        @JavascriptInterface
        fun save(token: String, remote: String, auto: Boolean, keep: Boolean) {
            prefs.edit()
                .putString("token", token.trim())
                .putString("remote", remote.trim())
                .putBoolean("auto", auto)
                .putBoolean("keep", keep)
                .remove("last")
                .apply()
            discovered.clear()
            ui.post {
                applyKeepOn()
                startConnect()
            }
        }

        @JavascriptInterface
        fun retry() {
            ui.post { startConnect() }
        }

        @JavascriptInterface
        fun discover() {
            forceDiscovery = true
            ui.post { startConnect() }
        }

        @JavascriptInterface
        fun openPanel(addr: String) {
            ui.post { loadPanel(addr) }
        }

        @JavascriptInterface
        fun settings() {
            ui.post { showConnect(false) }
        }

        @JavascriptInterface
        fun reconnect() {
            ui.post { showConnect(true) }
        }

        @JavascriptInterface
        fun getFullscreen(): Boolean = prefs.getBoolean("full", true)

        @JavascriptInterface
        fun setFullscreen(on: Boolean) {
            prefs.edit().putBoolean("full", on).apply()
            ui.post { if (mode == "panel") hideBars() }
        }

        @JavascriptInterface
        fun setTheme(t: String) {
            prefs.edit().putString("theme", t).apply()
        }

        /** Testi legali inclusi nell'app (licenza GPL-3.0, componenti di terze parti, avviso di copyright). */
        @JavascriptInterface
        fun readAsset(name: String): String {
            val ok = name == "LICENSE" || name == "THIRD_PARTY_NOTICES.md" || name == "COPYRIGHT-NOTICE.txt"
            if (!ok) return ""
            return try {
                assets.open(name).bufferedReader().use { it.readText() }
            } catch (e: Exception) {
                ""
            }
        }

        @JavascriptInterface
        fun deviceInfo(): String {
            return readDeviceInfo()
        }
    }
}
