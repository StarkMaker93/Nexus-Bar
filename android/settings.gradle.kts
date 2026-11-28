// RYGER NEXUS MOBILE — Copyright (C) 2026 Starkmaker (RYGER-93)
// SPDX-License-Identifier: GPL-3.0-only

pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "RYGER-NEXUS-MOBILE"
include(":app")
