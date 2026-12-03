#!/usr/bin/env bash
# Adds a description and topics to the public repositories, so they can be found in
# GitHub search, on GitHub topic pages and in Google. Read each line before running:
# it changes what the public sees on your repositories.
#
#   bash scripts/set_repo_metadata.sh
set -euo pipefail
OWNER=Mazharul77
SITE=https://mazharul77.github.io/

edit() {   # edit <repo> "<description>" topic1 topic2 ...
  local repo=$1 description=$2; shift 2
  local flags=()
  for topic in "$@"; do flags+=(--add-topic "$topic"); done
  gh repo edit "$OWNER/$repo" --description "$description" "${flags[@]}"
  echo "updated $repo"
}

# The profile page itself (run after the repository exists)
gh repo edit "$OWNER/$OWNER" --homepage "$SITE" \
  --description "Mazharul Islam Bhuiyan: Senior Odoo Developer & Software Engineer in Dhaka, Bangladesh. Odoo 13-19, Python, PostgreSQL, REST APIs." \
  --add-topic odoo --add-topic odoo-developer --add-topic odoo-19 --add-topic erp --add-topic python \
  --add-topic postgresql --add-topic rest-api --add-topic software-engineer --add-topic bangladesh --add-topic profile-readme

edit OpenCV_min_Projects "Computer vision mini projects in Python: hand and finger landmark detection, virtual mouse pointer and eye-controlled mouse with OpenCV and MediaPipe." \
  opencv mediapipe computer-vision python hand-tracking
edit Django_Project_Bhuiyan_Ecommerce "Django web project with authentication, employee, services and contact apps." \
  django python ecommerce web-development
edit Node_React_Js "JavaScript deep-dive exercises: prototypes, destructuring, DOM, array operations and API requests." \
  javascript nodejs react learning
edit igloo-builder "React single-page application built with Create React App." \
  react javascript frontend
edit Exam_4_reg_log "PHP and MySQL registration, login and user management with sessions." \
  php mysql authentication crud
edit Exam_5_ "PHP problem-solving exercises: palindrome, substring match and digit sums." \
  php problem-solving
edit Self_Sloving_Practice "Python practice from basics to advanced: strings, dictionaries, file operations, exceptions and copying." \
  python problem-solving practice
edit ProblemSolving_restart_Python "Python problem-solving exercises: geometry, arithmetic, conversions and conditionals." \
  python problem-solving practice
edit PY_OOP "Python object-oriented programming: classes, iterators, generators, permutations and combinations." \
  python oop
edit Numpy_Py_Modules "NumPy array examples: creation, indexing, slicing, joining, splitting, searching, sorting and filtering." \
  python numpy data-science
edit random_Numpy "NumPy random module examples: normal, binomial, Poisson, exponential, chi-square and other distributions." \
  python numpy statistics data-science
edit GIT_FullStakeDevelopment "Front-end practice: responsive layouts with HTML, CSS and Bootstrap 5, a coffee shop page and a portfolio." \
  html css bootstrap5 responsive-design frontend
edit HTML_Advance_Journey "HTML and CSS from basic to advanced: layouts, form validation and a sample blog." \
  html css frontend learning
edit Form "HTML form example." html forms
edit Ecommerce_Web_Site "Static e-commerce website in HTML and CSS: products, customers, careers, certificates and news pages." \
  html css ecommerce static-site
edit e_sign "HTML e-mail signature template." html email-signature
edit Email_Signature "HTML e-mail signature template with images." html email-signature
edit GIT_services "HTML e-mail newsletter for an IT services company." html email-newsletter
edit Updated_goInooT_services "Updated HTML e-mail newsletter for an IT services company." html email-newsletter

# Left for you to describe or tidy up (I could not tell what they are, or they are empty):
#   takar-hishab, Codexp_design_26, django-coding-test-master   -> add your own description
#   odoo__eCommerce, React_projects, oracleProject              -> empty: fill, archive or make private
