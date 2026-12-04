# native methods
-keep class com.b44t.messenger.** { * ; }

# Keep metadata needed by the JSON parser
-keep class chat.delta.rpc.** { * ; }
-keepattributes *Annotation*,EnclosingMethod,Signature
-keepnames class com.fasterxml.jackson.** { *; }

# unused SealedData constructor needed by JsonUtils
-keep class org.thoughtcrime.securesms.crypto.KeyStoreHelper* { *; }

-dontwarn com.google.firebase.analytics.connector.AnalyticsConnector

# Keep WebRTC classes
-keep class org.webrtc.** { *; }
-keepclassmembers class org.webrtc.** { *; }
-keepattributes InnerClasses

# WorkManager-related rules
-keep class * extends androidx.room.RoomDatabase { *; }

# ---------------------------------------------------------------------------
# TGDELTA: compileOnly dependency surfaces.
#
# :tgui vendors Telegram's source, which references a large surface of
# out-of-scope third-party libraries (billing, GMS, Firebase, MLKit, Stripe,
# mp4parser, markwon, ...). Those are declared `compileOnly` in tgui/build.gradle
# so they satisfy javac but ship **nothing** in the APK (verified: 0 classes of
# each package in classes.jar). R8 therefore sees references to classes that
# are intentionally absent; these rules silence exactly those references.
#
# The code paths behind them (payments, cast, Telegram login via Google,
# premium billing, ...) are out of scope and never invoked by this fork.
# ---------------------------------------------------------------------------
-dontwarn android.hardware.fingerprint.**
-dontwarn com.android.billingclient.api.**
-dontwarn com.coremedia.iso.**
-dontwarn com.google.android.gms.**
-dontwarn com.google.android.play.core.integrity.**
-dontwarn com.google.android.recaptcha.**
-dontwarn com.google.firebase.**
-dontwarn com.google.gson.**
-dontwarn com.google.mlkit.**
-dontwarn com.googlecode.mp4parser.**
-dontwarn com.mp4parser.**
-dontwarn com.neovisionaries.ws.client.**
-dontwarn com.stripe.android.**
-dontwarn fi.iki.elonen.**
-dontwarn io.noties.markwon.**
-dontwarn org.aspectj.**
-dontwarn org.checkerframework.**
-dontwarn org.commonmark.**
-dontwarn org.scilab.forge.jlatexmath.**
-dontwarn ru.noties.jlatexmath.**
-dontwarn androidx.car.**
-dontwarn androidx.mediarouter.**
-dontwarn androidx.webkit.**
-dontwarn com.google.zxing.**
