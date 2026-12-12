package it.andrea.lotteria

import android.Manifest
import android.net.Uri
import android.os.Build
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.result.contract.ActivityResultContracts
import androidx.browser.customtabs.CustomTabsIntent
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import java.util.Locale

class MainActivity : ComponentActivity() {

    private val askNotifications =
        registerForActivityResult(ActivityResultContracts.RequestPermission()) { }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (Build.VERSION.SDK_INT >= 33) askNotifications.launch(Manifest.permission.POST_NOTIFICATIONS)
        ReminderWorker.schedule(this)
        setContent { MaterialTheme { Surface { HomeScreen() } } }
    }
}

private val fmt = DateTimeFormatter.ofPattern("EEEE d MMMM", Locale.ITALIAN)

@Composable
private fun HomeScreen() {
    val ctx = LocalContext.current
    var saved by remember { mutableStateOf(LotteryCode.load(ctx)) }
    var input by remember { mutableStateOf(saved ?: "") }
    val today = LocalDate.now()
    val weekly = DrawCalendar.nextWeeklyDraw(today)
    val monthly = DrawCalendar.nextMonthlyDraw(today)

    Column(
        Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(20.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)
    ) {
        Text("Lotteria degli Scontrini", fontSize = 24.sp, fontWeight = FontWeight.Bold)

        // Codice personale
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Il tuo codice lotteria", fontWeight = FontWeight.SemiBold)
                val normalized = LotteryCode.normalize(input)
                OutlinedTextField(
                    value = input,
                    onValueChange = { input = it.uppercase().take(8) },
                    singleLine = true,
                    isError = input.isNotEmpty() && !LotteryCode.isValid(normalized),
                    supportingText = { Text("8 caratteri, lo trovi sul portale lotteria") },
                    modifier = Modifier.fillMaxWidth()
                )
                Button(
                    enabled = LotteryCode.isValid(normalized) && normalized != saved,
                    onClick = { LotteryCode.save(ctx, normalized); saved = normalized }
                ) { Text("Salva") }
            }
        }

        // Codice a barre da mostrare in cassa
        saved?.let { code ->
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Da mostrare alla cassa (paga con carta)", fontWeight = FontWeight.SemiBold)
                    val bmp = remember(code) { LotteryCode.barcode(code).asImageBitmap() }
                    Image(bmp, contentDescription = "Codice a barre $code", Modifier.fillMaxWidth())
                    Text(code, fontFamily = FontFamily.Monospace, fontSize = 22.sp)
                }
            }
        }

        // Prossime estrazioni
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Text("Prossime estrazioni", fontWeight = FontWeight.SemiBold)
                Text("Settimanale: ${fmt.format(weekly)}")
                Text("Mensile: ${fmt.format(monthly)}")
                Text(
                    "Notifica ogni giovedì alle 17. Festivi e annuale: verifica sul portale.",
                    style = MaterialTheme.typography.bodySmall
                )
            }
        }

        Button(
            modifier = Modifier.fillMaxWidth(),
            onClick = { CustomTabsIntent.Builder().build().launchUrl(ctx, Uri.parse(PORTAL_URL)) }
        ) { Text("Controlla se hai vinto (area riservata)") }

        Text(
            "Le vincite legate al codice personale si vedono solo nell'area riservata con SPID, CIE o CNS. " +
                "In caso di vincita arriva anche una comunicazione al recapito registrato.",
            style = MaterialTheme.typography.bodySmall
        )
    }
}
