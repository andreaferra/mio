package it.andrea.lotteria

import java.time.DayOfWeek
import java.time.LocalDate
import java.time.LocalDateTime
import java.time.LocalTime
import java.time.temporal.TemporalAdjusters

/**
 * Calendario delle estrazioni:
 *  - settimanale: ogni giovedì (scontrini da lunedì a domenica della settimana prima)
 *  - mensile: il secondo giovedì del mese
 * Le date speciali (festivi, estrazione annuale) vanno verificate sul portale.
 */
object DrawCalendar {

    /** Ora dopo la quale considerare pubblicati i risultati del giovedì. */
    val RESULTS_TIME: LocalTime = LocalTime.of(17, 0)

    fun nextWeeklyDraw(from: LocalDate): LocalDate =
        from.with(TemporalAdjusters.nextOrSame(DayOfWeek.THURSDAY))

    fun secondThursday(year: Int, month: Int): LocalDate =
        LocalDate.of(year, month, 1).with(TemporalAdjusters.dayOfWeekInMonth(2, DayOfWeek.THURSDAY))

    fun nextMonthlyDraw(from: LocalDate): LocalDate {
        val thisMonth = secondThursday(from.year, from.monthValue)
        if (!thisMonth.isBefore(from)) return thisMonth
        val next = from.plusMonths(1)
        return secondThursday(next.year, next.monthValue)
    }

    fun isMonthlyDraw(date: LocalDate): Boolean =
        date == secondThursday(date.year, date.monthValue)

    /** Prossimo momento in cui mandare il promemoria (giovedì alle 17). */
    fun nextReminder(now: LocalDateTime): LocalDateTime {
        val todayAt = now.toLocalDate().atTime(RESULTS_TIME)
        if (now.dayOfWeek == DayOfWeek.THURSDAY && now.isBefore(todayAt)) return todayAt
        return now.toLocalDate()
            .with(TemporalAdjusters.next(DayOfWeek.THURSDAY))
            .atTime(RESULTS_TIME)
    }
}
