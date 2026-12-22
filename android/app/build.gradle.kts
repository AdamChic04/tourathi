plugins {
    id("com.android.application")
    id("kotlin-android")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

android {
    namespace = "com.tourathi.tourathi"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = "27.0.12077973"

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_11
        targetCompatibility = JavaVersion.VERSION_11
    }

    kotlinOptions {
        jvmTarget = JavaVersion.VERSION_11.toString()
    }

    defaultConfig {
        // TODO: Specify your own unique Application ID (https://developer.android.com/studio/build/application-id.html).
        applicationId = "com.tourathi.tourathi"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = maxOf(flutter.minSdkVersion, 24)
        targetSdk = flutter.targetSdkVersion
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    val releaseStore = System.getenv("TOURATHI_KEYSTORE_PATH")
    if (!releaseStore.isNullOrBlank()) {
        signingConfigs.create("production") {
            storeFile = file(releaseStore)
            storePassword = System.getenv("TOURATHI_KEYSTORE_PASSWORD")
            keyAlias = System.getenv("TOURATHI_KEY_ALIAS")
            keyPassword = System.getenv("TOURATHI_KEY_PASSWORD")
        }
    }

    buildTypes {
        release {
            // Release signing is configured with environment variables.
            signingConfig = signingConfigs.findByName("production")
        }
    }
}

dependencies {
    implementation("com.google.ar:core:1.46.0")
}

flutter {
    source = "../.."
}
