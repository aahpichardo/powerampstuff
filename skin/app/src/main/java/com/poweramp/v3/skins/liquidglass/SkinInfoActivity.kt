package com.poweramp.v3.skins.liquidglass

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.view.View
import android.widget.TextView
import android.widget.Toast

/**
 * Pantalla de la skin.
 *
 * No es un reproductor: solo aplica el tema en Poweramp y abre sus ajustes.
 * El tema en sí vive en `res/values/styles.xml` y `res/xml/skins.xml`.
 */
class SkinInfoActivity : Activity() {

    companion object {
        private const val POWERAMP_PACKAGE = "com.maxmpz.audioplayer"
        private const val API_COMMAND = "com.maxmpz.audioplayer.API_COMMAND"
        private const val STARTUP_ACTIVITY = "com.maxmpz.audioplayer.StartupActivity"
        private const val SETTINGS_ACTIVITY = "com.maxmpz.audioplayer.SettingsActivity"
        private const val REQUEST_THEME_SETTINGS = 1
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_skin_info)
    }

    override fun onResume() {
        super.onResume()
        updateStatus()
    }

    /** Poweramp abre esta actividad desde sus ajustes de tema (SKIN_MAIN). */
    fun applySkin(@Suppress("UNUSED_PARAMETER") view: View?) {
        val pak = powerampPackage()
        if (pak == null) {
            Toast.makeText(this, R.string.poweramp_missing, Toast.LENGTH_LONG).show()
            return
        }

        val intent = Intent(Intent.ACTION_MAIN)
            .setClassName(pak, STARTUP_ACTIVITY)
            .putExtra("theme_pak", packageName)
            .putExtra("theme_id", R.style.LiquidGlass)

        runCatching { startActivity(intent) }
            .onSuccess {
                Toast.makeText(this, R.string.theme_applied_toast, Toast.LENGTH_SHORT).show()
                finish()
            }
            .onFailure { Toast.makeText(this, R.string.poweramp_missing, Toast.LENGTH_LONG).show() }
    }

    /** Abre los ajustes de la skin dentro de Poweramp. */
    fun openSkinSettings(@Suppress("UNUSED_PARAMETER") view: View?) {
        val pak = powerampPackage()
        if (pak == null) {
            Toast.makeText(this, R.string.poweramp_missing, Toast.LENGTH_LONG).show()
            return
        }

        val intent = Intent(Intent.ACTION_MAIN)
            .setClassName(pak, SETTINGS_ACTIVITY)
            .putExtra("open", "theme")
            .putExtra("theme_pak", packageName)
            .putExtra("theme_id", R.style.LiquidGlass)

        runCatching { startActivityForResult(intent, REQUEST_THEME_SETTINGS) }
            .onFailure { Toast.makeText(this, R.string.poweramp_missing, Toast.LENGTH_LONG).show() }
    }

    private fun updateStatus() {
        val status = findViewById<TextView>(R.id.poweramp_status)
        val installed = powerampPackage() != null

        status.setText(if (installed) R.string.poweramp_ready else R.string.poweramp_missing)
        @Suppress("DEPRECATION")
        status.setTextColor(
            resources.getColor(if (installed) R.color.lg_text_primary else R.color.lg_track_meta)
        )

        findViewById<View>(R.id.apply_button).isEnabled = installed
        findViewById<View>(R.id.settings_button).isEnabled = installed
    }

    /**
     * Poweramp puede estar instalado con otro package en algunas ediciones.
     * Primero comprobamos el package estándar y, si no, cualquier app que
     * responda al intent de la API.
     */
    private fun powerampPackage(): String? {
        val standard = runCatching {
            packageManager.getPackageInfo(POWERAMP_PACKAGE, 0)
        }.getOrNull()
        if (standard != null) return POWERAMP_PACKAGE

        val candidates = packageManager.queryIntentActivities(Intent(API_COMMAND), 0)
        return candidates.firstOrNull()?.activityInfo?.packageName
    }
}
