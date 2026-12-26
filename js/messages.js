/* Sentences used by the scripts, one block per language.
   The language is read from <html lang="..."> on each page. */
(function () {
  'use strict';

  var messages = {
    en: {
      'error.name': 'Please enter your name.',
      'error.email': 'Please enter an email address we can reply to, such as name@example.com.',
      'error.country': 'Please tell us which country you are writing from.',
      'error.guests': 'Please enter a whole number from 1 to 30.',
      'error.arrival': 'Please choose a date from today onwards.',
      'error.departure': 'Departure has to be after arrival.',
      'error.message': 'Please write a short message.',
      'error.consent': 'Please confirm that you have read the privacy policy.',
      'form.sending': 'Sending…',
      'form.copied': 'Copied',
      'status.sent.title': 'Your enquiry has been sent.',
      'status.sent.text': 'Thank you. We will reply to the email address you gave.',
      'status.failed.title': 'Your enquiry was not sent.',
      'status.failed.text': 'Something went wrong on the way. Everything you wrote is still here, so please try again in a moment.',
      'status.offline.text': 'You appear to be offline. Everything you wrote is still here. Reconnect and send it again.',
      'status.off.text': 'This form is not connected to an email address yet. Everything you wrote is still here, and you can copy it to keep.',
      'viewer.open': 'Enlarge photograph'
    },
    it: {
      'error.name': 'Inserite il vostro nome.',
      'error.email': 'Inserite un indirizzo email a cui rispondere, come nome@esempio.it.',
      'error.country': 'Indicate il Paese da cui scrivete.',
      'error.guests': 'Inserite un numero intero da 1 a 30.',
      'error.arrival': 'Scegliete una data da oggi in poi.',
      'error.departure': 'La partenza deve essere dopo l’arrivo.',
      'error.message': 'Scrivete un breve messaggio.',
      'error.consent': 'Confermate di aver letto l’informativa sulla privacy.',
      'form.sending': 'Invio in corso…',
      'form.copied': 'Copiato',
      'status.sent.title': 'La richiesta è stata inviata.',
      'status.sent.text': 'Grazie. Risponderemo all’indirizzo email che avete indicato.',
      'status.failed.title': 'La richiesta non è stata inviata.',
      'status.failed.text': 'Qualcosa non ha funzionato durante l’invio. Quello che avete scritto è ancora qui: riprovate tra poco.',
      'status.offline.text': 'Sembra che siate offline. Quello che avete scritto è ancora qui: riconnettetevi e inviate di nuovo.',
      'status.off.text': 'Questo modulo non è ancora collegato a un indirizzo email. Quello che avete scritto è ancora qui, e potete copiarlo per conservarlo.',
      'viewer.open': 'Ingrandisci la fotografia'
    },
    fr: {
      'error.name': 'Indiquez votre nom.',
      'error.email': 'Indiquez une adresse e-mail où vous répondre, comme nom@exemple.fr.',
      'error.country': 'Indiquez le pays d’où vous écrivez.',
      'error.guests': 'Indiquez un nombre entier de 1 à 30.',
      'error.arrival': 'Choisissez une date à partir d’aujourd’hui.',
      'error.departure': 'Le départ doit être après l’arrivée.',
      'error.message': 'Écrivez un court message.',
      'error.consent': 'Confirmez que vous avez lu la politique de confidentialité.',
      'form.sending': 'Envoi en cours…',
      'form.copied': 'Copié',
      'status.sent.title': 'Votre demande est envoyée.',
      'status.sent.text': 'Merci. Nous répondrons à l’adresse e-mail que vous avez indiquée.',
      'status.failed.title': 'Votre demande n’a pas été envoyée.',
      'status.failed.text': 'Quelque chose n’a pas fonctionné pendant l’envoi. Tout ce que vous avez écrit est encore là : réessayez dans un instant.',
      'status.offline.text': 'Vous semblez être hors connexion. Tout ce que vous avez écrit est encore là : reconnectez-vous et envoyez à nouveau.',
      'status.off.text': 'Ce formulaire n’est pas encore relié à une adresse e-mail. Tout ce que vous avez écrit est encore là, et vous pouvez le copier.',
      'viewer.open': 'Agrandir la photographie'
    },
    de: {
      'error.name': 'Bitte geben Sie Ihren Namen ein.',
      'error.email': 'Bitte geben Sie eine E-Mail-Adresse für unsere Antwort ein, zum Beispiel name@beispiel.de.',
      'error.country': 'Bitte sagen Sie uns, aus welchem Land Sie schreiben.',
      'error.guests': 'Bitte geben Sie eine ganze Zahl von 1 bis 30 ein.',
      'error.arrival': 'Bitte wählen Sie ein Datum ab heute.',
      'error.departure': 'Die Abreise muss nach der Anreise liegen.',
      'error.message': 'Bitte schreiben Sie eine kurze Nachricht.',
      'error.consent': 'Bitte bestätigen Sie, dass Sie die Datenschutzerklärung gelesen haben.',
      'form.sending': 'Wird gesendet…',
      'form.copied': 'Kopiert',
      'status.sent.title': 'Ihre Anfrage ist gesendet.',
      'status.sent.text': 'Vielen Dank. Wir antworten an die angegebene E-Mail-Adresse.',
      'status.failed.title': 'Ihre Anfrage wurde nicht gesendet.',
      'status.failed.text': 'Beim Senden ist etwas schiefgegangen. Ihr Text ist noch da. Bitte versuchen Sie es gleich noch einmal.',
      'status.offline.text': 'Sie scheinen offline zu sein. Ihr Text ist noch da. Stellen Sie die Verbindung her und senden Sie erneut.',
      'status.off.text': 'Dieses Formular ist noch mit keiner E-Mail-Adresse verbunden. Ihr Text ist noch da, und Sie können ihn kopieren.',
      'viewer.open': 'Foto vergrößern'
    }
  };

  var own = messages[document.documentElement.lang] || messages.en;
  window.t = function (key) { return own[key] || messages.en[key] || ''; };
})();
