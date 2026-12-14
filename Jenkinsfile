pipeline {
    agent any

    parameters {
        choice(
            name: 'ENV',
            choices: ['dev', 'staging', 'prod'],
            description: 'Target environment'
        )
        choice(
            name: 'BROWSER',
            choices: ['chromium', 'firefox', 'webkit'],
            description: 'Browser to test against'
        )
        choice(
            name: 'MARKER',
            choices: ['smoke', 'regression', 'ui', 'api'],
            description: 'pytest marker filter'
        )
    }

    environment {
        PYTHON = 'python3'
        VENV_DIR = '.venv'
    }

    stages {
        stage('Setup') {
            steps {
                sh """
                    ${PYTHON} -m venv ${VENV_DIR}
                    . ${VENV_DIR}/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    playwright install --with-deps ${params.BROWSER}
                """
            }
        }

        stage('Run Tests') {
            steps {
                sh """
                    . ${VENV_DIR}/bin/activate
                    rm -rf allure-results test-results reports/*
                    ENV=${params.ENV} \\
                    BROWSER=${params.BROWSER} \\
                    HEADLESS=true \\
                    pytest -m ${params.MARKER} \\
                        --browser ${params.BROWSER} \\
                        -v \\
                        --junitxml=reports/junit.xml
                """
            }
        }
    }

    post {
        always {
            allure([
                includeProperties: false,
                jdk: '',
                reportBuildPolicy: 'ALWAYS',
                results: [[path: 'allure-results']]
            ])
            publishHTML([
                allowMissing: true,
                alwaysLinkToLastBuild: true,
                keepAll: true,
                reportDir: 'reports',
                reportFiles: 'report.html',
                reportName: 'Pytest HTML Report'
            ])
            junit allowEmptyResults: true, testResults: 'reports/junit.xml'
            archiveArtifacts(
                artifacts: 'reports/**/*,allure-results/**/*,test-results/**/*',
                allowEmptyArchive: true
            )
        }
        cleanup {
            sh "rm -rf ${VENV_DIR}"
        }
    }
}
