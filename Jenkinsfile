// Declarative pipeline: start the app with Docker Compose, run the tests in
// the Playwright container, then publish the results.
//
// Needs on the Jenkins agent: Docker with the Compose plugin.
// Needs in Jenkins: a "Username with password" credential with the ID
// "todo-test-user" (for the demo app use demo / demo123).

pipeline {
    agent any

    parameters {
        choice(name: 'SUITE', choices: ['smoke', 'full'], description: 'Which tests to run')
    }

    triggers {
        cron('H 2 * * *')   // nightly; scheduled runs always use the full suite
    }

    options {
        timeout(time: 20, unit: 'MINUTES')
        buildDiscarder(logRotator(numToKeepStr: '20'))
        disableConcurrentBuilds()
    }

    environment {
        // A unique project name keeps this build's containers separate from others.
        COMPOSE_PROJECT_NAME = "todo-ci-${env.BUILD_NUMBER}"
        // Credentials binding: creates TEST_CREDS_USR and TEST_CREDS_PSW, masked in logs.
        // They are passed on by the shell (\$VAR), never by Groovy ("${VAR}"),
        // so the secret is never written into the script Jenkins runs.
        TEST_CREDS = credentials('todo-test-user')
    }

    stages {
        stage('Start app') {
            steps {
                sh 'TEST_USER="$TEST_CREDS_USR" TEST_PASSWORD="$TEST_CREDS_PSW" docker compose up -d --build --wait app'
            }
        }

        stage('Run tests') {
            steps {
                script {
                    def nightly = !currentBuild.getBuildCauses('hudson.triggers.TimerTrigger$TimerTriggerCause').isEmpty()
                    def markerArgs = (params.SUITE == 'smoke' && !nightly) ? '-m smoke' : ''
                    echo "Running ${markerArgs ? 'smoke' : 'full'} suite"

                    def rc = sh(
                        returnStatus: true,
                        script: "TEST_USER=\"\$TEST_CREDS_USR\" TEST_PASSWORD=\"\$TEST_CREDS_PSW\" " +
                                "docker compose --profile tests run --name \"\$COMPOSE_PROJECT_NAME-tests\" tests ${markerArgs} --reruns 1"
                    )
                    // pytest exit codes: 0 = all passed, 1 = some tests failed, anything else = broken run.
                    // Failed tests mark the build UNSTABLE (yellow) through the junit step below;
                    // a broken run (bad config, app down, no tests collected) fails it (red).
                    if (rc > 1) {
                        error("pytest did not run properly (exit code ${rc})")
                    }
                }
            }
        }
    }

    post {
        always {
            // Copy reports out of the test container so Jenkins can publish them.
            sh '''
                rm -rf test-results
                docker cp "${COMPOSE_PROJECT_NAME}-tests:/work/test-results" ./test-results || true
                docker compose logs app > app.log 2>&1 || true
            '''
            junit allowEmptyResults: true, testResults: 'test-results/junit.xml'
            archiveArtifacts allowEmptyArchive: true, artifacts: 'test-results/**, app.log'
            sh '''
                docker rm -f "${COMPOSE_PROJECT_NAME}-tests" || true
                docker compose --profile tests down --remove-orphans || true
            '''
        }
    }
}
