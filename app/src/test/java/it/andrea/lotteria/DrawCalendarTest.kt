package it.andrea.lotteria

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.time.LocalDate
import java.time.LocalDateTime

class DrawCalendarTest {

    @Test fun weeklyFromSaturday() =
        assertEquals(LocalDate.of(2026, 12, 17), DrawCalendar.nextWeeklyDraw(LocalDate.of(2026, 12, 12)))

    @Test fun secondThursdayDecember2026() =
        assertEquals(LocalDate.of(2026, 12, 10), DrawCalendar.secondThursday(2026, 12))

    @Test fun monthlyRollsToNextMonth() =
        assertEquals(LocalDate.of(2027, 1, 14), DrawCalendar.nextMonthlyDraw(LocalDate.of(2026, 12, 12)))

    @Test fun monthlyFlag() = assertTrue(DrawCalendar.isMonthlyDraw(LocalDate.of(2027, 1, 14)))

    @Test fun reminderSameThursdayBefore17() =
        assertEquals(
            LocalDateTime.of(2026, 12, 17, 17, 0),
            DrawCalendar.nextReminder(LocalDateTime.of(2026, 12, 17, 9, 0))
        )

    @Test fun reminderThursdayAfter17GoesToNextWeek() =
        assertEquals(
            LocalDateTime.of(2026, 12, 24, 17, 0),
            DrawCalendar.nextReminder(LocalDateTime.of(2026, 12, 17, 18, 0))
        )
}
