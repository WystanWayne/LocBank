import sys
from PyQt6.QtWidgets import QApplication, QMessageBox, QDialog
from Database import DatabaseManager
from Account_management import AuthenticationManager
from LogIn_GUI import LoginWindow
from Users_GUI import RegistrationWindow, CustomerDashboard
from Administrator_GUI import (
    AdminLoginWindow,
    AdministratorDashboard,
    AdminSetupDialog
)



class MainWindow:

    # Creates every window and connects their signals.
    def __init__(self, database):
        self.database = database
        self.authentication = AuthenticationManager(database)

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

        # Registration signals.
        self.registration_window.back_to_login.connect(self.show_login)

        # Administrator login signals.
        self.admin_login_window.admin_login_submitted.connect(
            self.admin_login
        )
        self.admin_login_window.back_to_login.connect(self.show_login)

    # Shows one window and hides all the other entry windows.
    def show_only(self, window):

        window.show()

        for other in (
            self.login_window,
            self.registration_window,
            self.admin_login_window
        ):
            if other is not window:
                other.hide()

    # Opens the customer login screen.
    def show_login(self):
        self.login_window.username_input.clear()
        self.login_window.password_input.clear()
        self.login_window.show_password_checkbox.setChecked(False)
        self.show_only(self.login_window)

    # Opens the customer registration form.
    def show_registration(self):
        self.show_only(self.registration_window)

    # Opens the separate administrator login view.
    def show_admin_login(self):
        self.admin_login_window.clear_form()
        self.show_only(self.admin_login_window)

    # Verifies customer credentials and opens the Customer dashboard.
    def customer_login(self, identifier, password):

        user = self.authentication.authenticate_customer(
            identifier, password
        )

        if user is None:
            QMessageBox.warning(
                self.login_window,
                "Login Error",
                "Incorrect username, email, contact number, or password."
            )
            return

        self.open_dashboard(user)

    # Verifies administrator credentials and opens the Administrator dashboard.
    def admin_login(self, username, password):

        user = self.authentication.authenticate_admin(username, password)

        if user is None:
            QMessageBox.warning(
                self.admin_login_window,
                "Login Error",
                "Incorrect administrator username or password."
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
                user.customer_id,
                user.full_name,
                self.database
            )

        self.dashboard.logout_requested.connect(self.logout)

        self.dashboard.show()

        self.login_window.hide()
        self.admin_login_window.hide()

    # Closes the dashboard and returns to the login screen.
    def logout(self):

        self.current_user = None

        if self.dashboard is not None:
            self.dashboard.close()
            self.dashboard = None

        self.show_login()


def main():

    app = QApplication(sys.argv)

    database = DatabaseManager()
    database.initialize_database()

    # Authorized first-time setup: the administrator is created once,
    # so no administrator credentials are hard-coded in the application.
    if not database.admin_exists():

        setup = AdminSetupDialog()

        if setup.exec() == QDialog.DialogCode.Accepted:
            database.create_initial_admin(
                setup.username_input.text().strip(),
                setup.password_input.text()
            )
        else:
            QMessageBox.information(
                None,
                "Administrator Not Set Up",
                "Administrator login will be unavailable until the "
                "first-time setup is completed on the next start."
            )

    window = MainWindow(database)
    window.show_login()

    exit_code = app.exec()

    database.close()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
