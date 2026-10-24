# Password reset and account lockout

Applies to: staff accounts in Active Directory and Microsoft Entra ID.

## Account locked after too many wrong passwords
1. Wait 15 minutes. The lockout clears by itself.
2. If it is urgent, the service desk unlocks the account in Active Directory Users and Computers: user, Properties, Account tab, tick "Unlock account".
3. Ask which devices still use the old password, such as phone mail or mapped drives. A saved old password keeps locking the account.

## Password expired or forgotten
1. Reset it at the self-service password portal: https://aka.ms/sspr
2. The new password needs at least 12 characters, with upper case, lower case and a number.
3. On a domain laptop, connect to the office network or VPN first, then lock the screen and sign in with the new password so Windows updates its saved credentials.

## MFA prompt does not arrive
1. Check that the phone has internet and the Authenticator app is up to date.
2. Use the code shown in the Authenticator app instead of waiting for the notification.
3. Still failing: open a ticket. The service desk can reset the MFA registration.