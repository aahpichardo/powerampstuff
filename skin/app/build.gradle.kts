plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

val powerampResources = rootProject.file("vendor/poweramp-resources.zip")

android {
    namespace = "com.poweramp.v3.skins.liquidglass"
    compileSdk = 36

    defaultConfig {
        applicationId = "com.poweramp.v3.skins.liquidglass"
        minSdk = 21
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlin {
        compilerOptions {
            jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17)
        }
    }

    lint {
        disable += setOf("ResAuto", "MissingTranslation", "OnClick", "ExtraTranslation")
    }

    androidResources {
        if (!powerampResources.exists()) {
            throw GradleException(
                "Falta ${powerampResources}. Ejecuta scripts/fetch-poweramp-resources.sh " +
                    "o copia Poweramp-build-1039-resources.zip en skin/vendor/."
            )
        }

        // Poweramp del API publica los recursos contra los que se enlaza la skin.
        additionalParameters += listOf(
            "--emit-ids", "$projectDir/stable-ids.txt",
            "--package-id", "0x80",
            "-I", powerampResources.absolutePath
        )

        val stableIds = file("stable-ids.txt")
        if (stableIds.exists()) {
            additionalParameters += listOf("--stable-ids", stableIds.absolutePath)
        }
    }
}
