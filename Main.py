import sys
import traceback
from datetime import datetime
from pathlib import Path
from PyQt6.QtWidgets import QApplication, QDialog

import Theme
import Feedback
from Database import DatabaseManager
from Account_management import AuthenticationManager, AccountManagement
from Requests import RequestManager, REACTIVATION, REJECTED
from LogIn_GUI import LoginWindow
from ForgotPassword_GUI import ForgotPasswordDialog
from Registration_GUI import RegistrationWindow
from Deactivated_GUI import DeactivatedDialog
from Users_GUI import CustomerDashboard
from Administrator_GUI import AdminLoginWindow, AdminSetupDialog
from Admin_Dashboard import AdministratorDashboard


class MainWindow:

    # Creates every window and connects their signals.
    def __init__(self, database):
        self.database = database
        self.authentication = AuthenticationManager(database)
        self.requests = RequestManager(database, AccountManagement(database))

        # The user who is currently signed in.
        self.current_user = None

        # The dashboard currently displayed.
        self.dashboard = None

        self.login_window = LoginWindow()
        self.registration_window = RegistrationWindow(database)
        self.admin_login_window = AdminLoginWindow()

        # Login screen signals.
        self.login_window.login_requested.connect(self.customer_login)
        self.login_window.register_requested.connect(self.show_registration)
        self.login_window.admin_login_requested.connect(self.show_admin_login)
        self.login_window.forgot_password_requested.connect(self.forgot_password)

        # Registration signals.
        self.registration_window.back_to_login.connect(self.show_login)
        self.registration_window.registration_completed.connect(
            self.registration_completed
        )

        # Administrator login signals.
        self.admin_login_window.admin_login_submitted.connect(self.admin_login)
        self.admin_login_window.back_to_login.connect(self.show_login)


    # Shows one window and hides all the other entry windows.
    def show_only(self, window):
        window.show()

        for other in (self.login_window, self.registration_window,
                      self.admin_login_window):
            if other is not window:
                other.hide()


    def show_login(self):
        self.login_window.clear_form()
        self.show_only(self.login_window)


    def show_registration(self):
        self.show_only(self.registration_window)


    def show_admin_login(self):
        self.admin_login_window.clear_form()
        self.show_only(self.admin_login_window)


    def forgot_password(self):
        ForgotPasswordDialog(self.authentication, self.login_window).exec()


    # Verifies customer credentials and opens the Customer dashboard.
    def customer_login(self, identifier, password):

        user = self.authentication.authenticate_customer(identifier, password)

        if user is None:
            self.login_window.show_login_error(
                "*Incorrect username/email/contact or password"
            )
            return

        # A deactivated account cannot be used. The customer is told and
        # may ask the administrator to reactivate it.
        if user.account_status != "Active":
            self.show_deactivated(user)
            return

        self.open_dashboard(user)


    def show_deactivated(self, user):
        latest = self.requests.get_latest(user.customer_id, REACTIVATION)
        declined = (
            latest is not None and latest["status"] == REJECTED
            and latest["customer_notified"] == 0
        )

        DeactivatedDialog(
            user, self.requests, declined, self.login_window
        ).exec()

        if declined:
            self.requests.mark_notified([latest["request_id"]])


    # Signs a newly registered customer in and opens their dashboard.
    def registration_completed(self, customer_id):
        user = self.authentication.load_customer(customer_id)
        self.open_dashboard(user)


    # Verifies administrator credentials and opens the Administrator dashboard.
    def admin_login(self, username, password):

        user = self.authentication.authenticate_admin(username, password)

        if user is None:
            self.admin_login_window.show_login_error(
                "*Incorrect administrator username or password"
            )
            return

        self.open_dashboard(user)


    # Displays the dashboard that matches the user's role.
    def open_dashboard(self, user):

        self.current_user = user

        if user.role == "Administrator":
            self.dashboard = AdministratorDashboard(user, self.database)
        else:
            self.dashboard = CustomerDashboard(
                user.customer_id, user.full_name, self.database
            )

        self.dashboard.logout_requested.connect(self.logout)
        self.dashboard.show()

        for window in (self.login_window, self.registration_window,
                       self.admin_login_window):
            window.hide()


    # Closes the dashboard and returns to the login screen.
    def logout(self):

        self.current_user = None

        # The login window is shown first, so the program never has a moment
        # without a visible window (which could make it quit).
        self.show_login()

        if self.dashboard is not None:
            self.dashboard.allow_close = True
            self.dashboard.close()
            self.dashboard.deleteLater()
            self.dashboard = None


ERROR_LOG = Path(__file__).parent / "Data" / "error_log.txt"


# Without this, one unexpected error inside a button or timer would close the
# whole program. Instead the error is saved to Data/error_log.txt and the user
# is told, and LocBank keeps running.
def handle_unexpected_error(error_type, error, trace):

    details = "".join(traceback.format_exception(error_type, error, trace))

    try:
        ERROR_LOG.parent.mkdir(exist_ok=True)

        with open(ERROR_LOG, "a", encoding="utf-8") as log:
            log.write(f"\n--- {datetime.now():%Y-%m-%d %H:%M:%S} ---\n{details}")
    except OSError:
        pass

    print(details, file=sys.stderr)

    if QApplication.instance() is not None:
        Feedback.show_error(
            None, "Something unexpected happened, but LocBank is still "
            "running. Please try again. The details were saved in "
            "Data/error_log.txt.", "Unexpected Error"
        )


def main():

    sys.excepthook = handle_unexpected_error

    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setStyleSheet(Theme.APP_STYLE)
    app.setWindowIcon(Theme.app_icon())

    database = DatabaseManager()
    database.initialize_database()

    # Authorized first-time setup: the administrator is created once,
    # so no administrator credentials are hard-coded in the application.
    if not database.admin_exists():

        setup = AdminSetupDialog()

        if setup.exec() == QDialog.DialogCode.Accepted:
            username, password = setup.get_credentials()
            database.create_initial_admin(username, password)
        else:
            Feedback.show_info(
                None, "Administrator login will be unavailable until the "
                "first-time setup is completed on the next start.",
                "Administrator Not Set Up"
            )

    window = MainWindow(database)
    window.show_login()

    exit_code = app.exec()

    database.close()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
