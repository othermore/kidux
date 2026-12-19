# Gmail

*[Versión en español](../../es/modules/gmail.md) · [Version française](../../fr/modules/gmail.md)* · [Back to the user guide](../user-guide.md#9-learning-modules) · Of the Kidux family: [Kydux, learn Python with magic](https://kydux.kidux.org)

**Gmail** provides direct, secure, and isolated webmail access to Google email accounts in the child's configured system language.

| | |
|---|---|
| **Recommended age** | From 8 years old and up |
| **Internet connection** | Required at all times to send and receive emails |
| **Web service** | [mail.google.com](https://mail.google.com/), operated by Google LLC. Kidux is not affiliated with or endorsed by Google. |

## What it is and how it works

This module provides a dedicated browser sandbox restricted strictly to the official Gmail web interface. To ensure child safety, navigation outside the webmail service (such as Google Search, YouTube, or external links within email messages) is completely blocked.

This module is strongly recommended for children under thirteen whose Google accounts are managed via **Google Family Link**, as Google's authentication policies prevent Family Link accounts from connecting to standard desktop mail clients (such as the [Mail](mail.md) module). It is also ideal for families who prefer the familiar webmail interface over a desktop client.

![Gmail](../../images/en/module-gmail.png)

## Configuration options for adults

Adults can configure account details in the **Modules** section of the adult settings panel to streamline sign-in:

| Setting | Description |
|---|---|
| **Email address** | The child's Google account email. When the module launches, Google's sign-in page opens with this address pre-filled. |

An adult should assist the child during the initial setup to enter the account password and complete two-factor authentication if requested by Google. Once authenticated, the session persists across application and system restarts. Kidux never stores or accesses the child's Google password, as authentication happens entirely within Google's secure login form.

## Important notes

- **Cloud message storage**: Email messages and attachments remain securely in Google's cloud storage without consuming local hard drive space.
- **Attachment previews**: Image and document attachments can be safely previewed within Gmail's built-in web viewer.
