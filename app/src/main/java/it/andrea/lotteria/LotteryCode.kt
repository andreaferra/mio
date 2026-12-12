package it.andrea.lotteria

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Color
import com.google.zxing.BarcodeFormat
import com.google.zxing.MultiFormatWriter

/** Il codice lotteria personale: 8 caratteri alfanumerici. */
object LotteryCode {
    private val REGEX = Regex("^[A-Z0-9]{8}$")

    fun normalize(input: String): String = input.trim().uppercase().replace(" ", "")
    fun isValid(code: String): Boolean = REGEX.matches(code)

    private const val PREFS = "lotteria"
    private const val KEY_CODE = "codice"

    fun load(ctx: Context): String? =
        ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getString(KEY_CODE, null)

    fun save(ctx: Context, code: String) =
        ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putString(KEY_CODE, code).apply()

    /** Codice a barre Code128, come quello generato dal portale, da mostrare alla cassa. */
    fun barcode(code: String, width: Int = 900, height: Int = 260): Bitmap {
        val matrix = MultiFormatWriter().encode(code, BarcodeFormat.CODE_128, width, height)
        val bmp = Bitmap.createBitmap(width, height, Bitmap.Config.RGB_565)
        for (x in 0 until width) for (y in 0 until height) {
            bmp.setPixel(x, y, if (matrix[x, y]) Color.BLACK else Color.WHITE)
        }
        return bmp
    }
}
