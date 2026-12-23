pipeline {
  agent any

  environment {
    IMAGE_TAG = "${env.BUILD_NUMBER}"
    SCORES_IMAGE = "sunandmoon90/world-of-games-scores"
    GAMES_IMAGE = "sunandmoon90/world-of-games-games"
    TEST_IMAGE = "sunandmoon90/world-of-games-tests"
    COMPOSE_PROJECT = "wog-test-${env.BUILD_NUMBER}"
    COMPOSE_FILE = "docker-compose.test.yml"
  }

  stages {
    stage('Build') {
      steps {
        sh '''
          set -eu
          docker build -f Dockerfile.scores -t "${SCORES_IMAGE}:${IMAGE_TAG}" .
          docker build -f Dockerfile.games -t "${GAMES_IMAGE}:${IMAGE_TAG}" .
          docker build -f Dockerfile.tests -t "${TEST_IMAGE}:${IMAGE_TAG}" .
        '''
      }
    }

    stage('Run') {
      steps {
        sh '''
          set -eu
          docker compose -p "${COMPOSE_PROJECT}" -f "${COMPOSE_FILE}" up -d --no-build --wait
          docker compose -p "${COMPOSE_PROJECT}" -f "${COMPOSE_FILE}" ps
          curl -fsS http://127.0.0.1:8777/health
        '''
      }
    }

    stage('Test') {
      steps {
        sh '''
          set -eu
          docker compose -p "${COMPOSE_PROJECT}" -f "${COMPOSE_FILE}" --profile test run --rm tester
        '''
      }
    }
  }

  post {
    success {
      withCredentials([usernamePassword(
        credentialsId: 'dockerhub',
        usernameVariable: 'DOCKERHUB_USER',
        passwordVariable: 'DOCKERHUB_TOKEN'
      )]) {
        sh '''
          set -eu
          echo "${DOCKERHUB_TOKEN}" | docker login -u "${DOCKERHUB_USER}" --password-stdin
          docker push "${SCORES_IMAGE}:${IMAGE_TAG}"
          docker push "${GAMES_IMAGE}:${IMAGE_TAG}"
        '''
      }
    }
    always {
      sh '''
        docker compose -p "${COMPOSE_PROJECT}" -f "${COMPOSE_FILE}" --profile test down -v --remove-orphans || true
      '''
    }
  }
}
