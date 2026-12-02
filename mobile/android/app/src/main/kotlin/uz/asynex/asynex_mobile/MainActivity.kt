package uz.asynex.asynex_mobile

import android.app.NotificationChannel
import android.app.NotificationManager
import android.os.Build
import android.os.Bundle
import io.flutter.embedding.android.FlutterActivity

class MainActivity : FlutterActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        createAnnouncementsChannel()
    }

    /**
     * Android 8+ da bildirishnomalar kanal orqali ko'rsatiladi. FCM orqali
     * kelgan e'lonlar shu kanalga tushadi (AndroidManifest dagi
     * `default_notification_channel_id`). Kanal allaqachon bo'lsa, qayta
     * yaratish hech narsani o'zgartirmaydi.
     */
    private fun createAnnouncementsChannel() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return
        val channel = NotificationChannel(
            ANNOUNCEMENTS_CHANNEL_ID,
            "E'lonlar",
            NotificationManager.IMPORTANCE_HIGH,
        ).apply {
            description = "Universitet e'lonlari va bildirishnomalar"
        }
        getSystemService(NotificationManager::class.java)
            ?.createNotificationChannel(channel)
    }

    companion object {
        const val ANNOUNCEMENTS_CHANNEL_ID = "asynex_announcements"
    }
}
