package it.andrea.lotteria

import android.Manifest
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import androidx.work.ExistingWorkPolicy
import androidx.work.OneTimeWorkRequestBuilder
import androidx.work.WorkManager
import androidx.work.Worker
import androidx.work.WorkerParameters
import java.time.Duration
import java.time.LocalDate
import java.time.LocalDateTime
import java.util.concurrent.TimeUnit

const val PORTAL_URL = "https://www.lotteriadegliscontrini.gov.it/"

/** Ogni giovedì pomeriggio avvisa che l'estrazione è avvenuta, poi si ripianifica. */
class ReminderWorker(ctx: Context, params: WorkerParameters) : Worker(ctx, params) {

    override fun doWork(): Result {
        notifyDraw(applicationContext, LocalDate.now())
        schedule(applicationContext)
        return Result.success()
    }

    companion object {
        private const val WORK_NAME = "promemoria_estrazione"
        private const val CHANNEL_ID = "estrazioni"

        fun schedule(ctx: Context) {
            val now = LocalDateTime.now()
            val delay = Duration.between(now, DrawCalendar.nextReminder(now)).toMillis()
            val request = OneTimeWorkRequestBuilder<ReminderWorker>()
                .setInitialDelay(delay, TimeUnit.MILLISECONDS)
                .build()
            WorkManager.getInstance(ctx)
                .enqueueUniqueWork(WORK_NAME, ExistingWorkPolicy.REPLACE, request)
        }

        fun notifyDraw(ctx: Context, date: LocalDate) {
            if (ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS)
                != PackageManager.PERMISSION_GRANTED
            ) return

            val nm = ctx.getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(
                NotificationChannel(CHANNEL_ID, "Estrazioni", NotificationManager.IMPORTANCE_DEFAULT)
            )
            val open = PendingIntent.getActivity(
                ctx, 0,
                Intent(Intent.ACTION_VIEW, Uri.parse(PORTAL_URL)),
                PendingIntent.FLAG_IMMUTABLE
            )
            val tipo = if (DrawCalendar.isMonthlyDraw(date)) "settimanale e mensile" else "settimanale"
            val n = NotificationCompat.Builder(ctx, CHANNEL_ID)
                .setSmallIcon(android.R.drawable.star_big_on)
                .setContentTitle("Estrazione $tipo fatta")
                .setContentText("Tocca per controllare nell'area riservata (SPID/CIE)")
                .setContentIntent(open)
                .setAutoCancel(true)
                .build()
            NotificationManagerCompat.from(ctx).notify(1, n)
        }
    }
}
