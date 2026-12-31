package de.sindbad.sindbad

import android.app.PendingIntent
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.content.pm.PackageInstaller
import android.os.Build
import android.os.Bundle
import io.flutter.embedding.android.FlutterActivity
import io.flutter.embedding.engine.FlutterEngine
import io.flutter.plugin.common.MethodChannel
import java.io.File
import kotlin.concurrent.thread

class MainActivity : FlutterActivity() {
    private val updateStatus = "de.sindbad.sindbad.UPDATE_STATUS"

    /** Wartet auf das Ende der Installation, siehe lib/net/updates.dart */
    private var waiting: MethodChannel.Result? = null
    @Volatile private var session = -1

    private val receiver = object : BroadcastReceiver() {
        override fun onReceive(context: Context, intent: Intent) {
            if (intent.getIntExtra(PackageInstaller.EXTRA_SESSION_ID, -1) != session) return
            when (intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)) {
                PackageInstaller.STATUS_PENDING_USER_ACTION -> {
                    @Suppress("DEPRECATION")
                    val question = intent.getParcelableExtra<Intent>(Intent.EXTRA_INTENT)
                    if (question == null) finishInstall("fehler", "Keine Nachfrage erhalten") else startActivity(question)
                }
                PackageInstaller.STATUS_SUCCESS -> finishInstall(null, null)
                PackageInstaller.STATUS_FAILURE_ABORTED -> finishInstall("abgebrochen", message(intent))
                PackageInstaller.STATUS_FAILURE_CONFLICT, PackageInstaller.STATUS_FAILURE_INCOMPATIBLE -> finishInstall("signatur", message(intent))
                PackageInstaller.STATUS_FAILURE_STORAGE -> finishInstall("speicher", message(intent))
                else -> finishInstall("fehler", message(intent))
            }
        }

        private fun message(intent: Intent) = intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Mehr als 60 Bilder zeichnet das Spiel nie. Ein Bildschirm mit 90 oder 120 Hz frischte sonst umsonst doppelt so oft auf.
        window.attributes = window.attributes.apply { preferredRefreshRate = 60f }
    }

    override fun configureFlutterEngine(flutterEngine: FlutterEngine) {
        super.configureFlutterEngine(flutterEngine)
        val filter = IntentFilter(updateStatus)
        if (Build.VERSION.SDK_INT >= 33) registerReceiver(receiver, filter, RECEIVER_NOT_EXPORTED) else registerReceiver(receiver, filter)
        MethodChannel(flutterEngine.dartExecutor.binaryMessenger, "sindbad/update").setMethodCallHandler { call, result ->
            when (call.method) {
                "version" -> result.success(packageManager.getPackageInfo(packageName, 0).versionName)
                "install" -> {
                    // Ein neuer Versuch löst den alten ab, falls dessen Nachfrage unbeantwortet blieb
                    finishInstall("abgebrochen", null)
                    waiting = result
                    val apk = File(call.arguments as String)
                    thread {
                        try {
                            install(apk)
                        } catch (e: Exception) {
                            runOnUiThread { finishInstall("fehler", e.message) }
                        }
                    }
                }
                else -> result.notImplemented()
            }
        }
    }

    override fun cleanUpFlutterEngine(flutterEngine: FlutterEngine) {
        unregisterReceiver(receiver)
        super.cleanUpFlutterEngine(flutterEngine)
    }

    private fun install(apk: File) {
        val installer = packageManager.packageInstaller
        // Reste früherer Versuche belegen sonst Speicher. Deren Abbruch gilt nicht dem neuen Versuch.
        session = -1
        installer.mySessions.forEach { installer.abandonSession(it.sessionId) }
        val params = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL)
        params.setAppPackageName(packageName)
        params.setSize(apk.length())
        val id = installer.createSession(params)
        session = id
        installer.openSession(id).use { open ->
            open.openWrite("sindbad.apk", 0, apk.length()).use { out ->
                apk.inputStream().use { it.copyTo(out, 1 shl 16) }
                open.fsync(out)
            }
            val status = Intent(updateStatus).setPackage(packageName)
            // Android trägt das Ergebnis in den Intent ein, deshalb muss er veränderlich sein
            val flags = PendingIntent.FLAG_UPDATE_CURRENT or if (Build.VERSION.SDK_INT >= 31) PendingIntent.FLAG_MUTABLE else 0
            open.commit(PendingIntent.getBroadcast(this, id, status, flags).intentSender)
        }
    }

    private fun finishInstall(code: String?, message: String?) {
        val result = waiting ?: return
        waiting = null
        if (code == null) result.success(null) else result.error(code, message, null)
    }
}
