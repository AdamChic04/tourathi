plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

android {
    namespace = "com.tourathi.tourathi"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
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

androidComponents {
    // 64-bit Intel is only used by emulators. Debug builds keep it, the published app does not need it.
    onVariants(selector().withBuildType("release")) { it.packaging.jniLibs.excludes.add("lib/x86_64/**") }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

dependencies {
    implementation("com.google.ar:core:1.46.0")
    // Recognises supported facades (SIFT + PnP). 16 KB page aligned.
    implementation("org.opencv:opencv:4.14.0")
    // Opt-in alerts near AR monuments.
    implementation("com.google.android.gms:play-services-location:21.3.0")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")
}

// The monument tests read these files, so a changed monument must run them again.
tasks.withType<Test>().configureEach {
    inputs.dir(rootProject.file("../assets/ar"))
}

flutter {
    source = "../.."
}
