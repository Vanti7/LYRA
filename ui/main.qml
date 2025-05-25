import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import QtQuick.Window 2.15
import "components"

ApplicationWindow {
    visible: true
    width: 1000
    height: 700
    title: "Lyra - Gestion de budget"

    ColumnLayout {
        anchors.fill: parent

        // Résumé et solde
        Label {
            id: incomeSummary
            text: "Total revenus : 0.00 €"
            color: "#FFFFFF"
            font.pixelSize: 16
            Layout.alignment: Qt.AlignHCenter
        }
        Label {
            id: expenseSummary
            text: "Total dépenses : 0.00 €"
            color: "#FFFFFF"
            font.pixelSize: 16
            Layout.alignment: Qt.AlignHCenter
        }
        Label {
            id: balanceLabel
            text: "Solde restant : 0.00 €"
            font.pixelSize: 22
            font.bold: true
            color: "#FFFFFF"
            Layout.alignment: Qt.AlignHCenter
        }

        // Gestion des catégories
        CategoryManager {
            Layout.fillWidth: true
            Layout.preferredHeight: 400
        }

        // Formulaire d'ajout des revenus
        IncomeForm {
            Layout.fillWidth: true
        }

        // Formulaire d'ajout des dépenses
        ExpenseForm {
            Layout.fillWidth: true
        }

        // Bouton de réinitialisation
        Button {
            id: resetButton
            text: "Réinitialiser tout"
            font.bold: true
            palette.buttonText: "#FFF"
            background: Rectangle { color: "#555"; radius: 4 }
            onClicked: {
                dialogTitle = "Tout supprimer ?"
                dialogAccepted = function() { budgetManager.reset_data() }
                confirmDialog.open()
            }
        }
    }

    // Dialog de confirmation réutilisable
    Dialogs {
        id: confirmDialog
        property string dialogTitle: ""
        property var dialogAccepted: function() {}
        title: dialogTitle
        onAccepted: {
            if (dialogAccepted) dialogAccepted()
        }
    }
}