// RYGER NEXUS MOBILE — Copyright (C) 2026 Starkmaker (RYGER-93)
// SPDX-License-Identifier: GPL-3.0-only
// This program is free software: you can redistribute it and/or modify it under the terms of the
// GNU General Public License version 3. It is distributed WITHOUT ANY WARRANTY. See the LICENSE file.

import java.io.File

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

// La versione ha un'unica fonte: il file VERSION nella radice del repository.
fun readVersionName(): String {
    val f = File(rootDir.parentFile, "VERSION")
    return if (f.exists()) f.readText().trim() else "0.0.0-dev"
}

android {
    namespace = "com.ryger.pannello"
    compileSdk = 34
    defaultConfig {
        // L'ID del pacchetto NON va cambiato: serve per aggiornare l'app già installata.
        applicationId = "com.ryger.pannello"
        minSdk = 24
        targetSdk = 34
        // Il numero di versione cresce a ogni build (lo imposta il workflow); in locale vale 1.
        versionCode = (System.getenv("RYGER_VERSION_CODE") ?: "1").toInt()
        versionName = readVersionName()
    }
    signingConfigs {
        // Firma fissa: la chiave arriva dai Secrets di GitHub (mai dal repository).
        create("release") {
            val ks = System.getenv("RYGER_KEYSTORE_FILE")
            if (ks != null && File(ks).exists()) {
                storeFile = File(ks)
                storePassword = System.getenv("RYGER_KEYSTORE_PASSWORD")
                keyAlias = System.getenv("RYGER_KEY_ALIAS") ?: "ryger-nexus"
                keyPassword = System.getenv("RYGER_KEYSTORE_PASSWORD")
                storeType = "pkcs12"
            }
        }
    }
    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("release")
        }
    }
    lint {
        checkReleaseBuilds = false
        abortOnError = false
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
// Nessuna libreria esterna: l'app usa solo le API di Android (e la libreria standard di Kotlin).
