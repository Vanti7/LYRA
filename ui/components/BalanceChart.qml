import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts

ColumnLayout {
    id: rootColumn
    spacing: 8
    Layout.fillWidth: true
    Layout.fillHeight: true
    Layout.minimumHeight: 200
    Layout.minimumWidth: 250

    required property var chartData

    // Sélecteur de mode
    RowLayout {
        Layout.fillWidth: true
        Layout.margins: 8
        spacing: 16

        Label {
            text: qsTr("Mode d'affichage:")
            color: "#FFFFFF"
        }

        ComboBox {
            id: viewMode
            model: [qsTr("Mois en cours (jour par jour)"), qsTr("Historique mensuel")]
            Layout.preferredWidth: 200
            onCurrentIndexChanged: chartView.updateData()
        }
    }

    // Graphique
    ChartView {
        id: chartView
        title: viewMode.currentIndex === 0 ? 
               qsTr("Évolution du solde - Mois en cours") : 
               qsTr("Évolution du solde - Historique mensuel")
        antialiasing: true
        theme: ChartView.ChartThemeDark
        backgroundColor: "#2C2C2C"
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.minimumHeight: 150
        Layout.minimumWidth: 250
        margins.top: 0
        margins.bottom: 0
        margins.left: 0
        margins.right: 0
        legend.visible: true
        legend.alignment: Qt.AlignBottom
        legend.color: "#FFFFFF"
        legend.labelColor: "#FFFFFF"

        // Axe des dates (X)
        DateTimeAxis {
            id: dateAxis
            format: viewMode.currentIndex === 0 ? "dd/MM" : "MM/yyyy"
            tickCount: viewMode.currentIndex === 0 ? 10 : 6
            labelsColor: "#FFFFFF"
            gridLineColor: "#404040"
        }

        // Axe des valeurs (Y)
        ValueAxis {
            id: valueAxis
            labelFormat: "%.2f €"
            labelsColor: "#FFFFFF"
            gridLineColor: "#404040"
        }

        // Série pour le solde cumulé
        LineSeries {
            id: balanceSeries
            name: qsTr("Solde")
            axisX: dateAxis
            axisY: valueAxis
            color: "#4CAF50"
            width: 2
        }

        // Série pour les revenus
        BarSeries {
            id: incomeSeries
            name: qsTr("Revenus")
            axisX: dateAxis
            axisY: valueAxis
            barWidth: 0.8
            visible: viewMode.currentIndex === 0
            
            BarSet {
                id: incomeSet
                label: qsTr("Revenus")
                color: "#90EE90"
                borderColor: "#90EE90"
            }
        }

        // Série pour les dépenses
        BarSeries {
            id: expenseSeries
            name: qsTr("Dépenses")
            axisX: dateAxis
            axisY: valueAxis
            barWidth: 0.8
            visible: viewMode.currentIndex === 0
            
            BarSet {
                id: expenseSet
                label: qsTr("Dépenses")
                color: "#FFB6C1"
                borderColor: "#FFB6C1"
            }
        }

        // Mise à jour des données
        function updateData() {
            if (!chartData) return;
            
            // Vider les séries
            balanceSeries.clear();
            incomeSet.values = [];
            expenseSet.values = [];
            
            // Variables pour les limites des axes
            var minValue = 0;
            var maxValue = 0;
            var minDate = new Date();
            var maxDate = new Date();
            var firstData = true;
            
            if (viewMode.currentIndex === 0 && chartData.dailyData) {
                // Mode journalier (mois en cours)
                chartData.dailyData.forEach(function(data) {
                    var date = new Date(data.date);
                    
                    if (firstData) {
                        minDate = date;
                        firstData = false;
                    }
                    maxDate = date;
                    
                    balanceSeries.append(date.getTime(), data.balance);
                    incomeSet.append(data.income);
                    expenseSet.append(-data.expenses);
                    
                    minValue = Math.min(minValue, data.balance, -data.expenses);
                    maxValue = Math.max(maxValue, data.balance, data.income);
                });
            } else if (viewMode.currentIndex === 1 && chartData.monthlyData) {
                // Mode mensuel (historique)
                chartData.monthlyData.forEach(function(data) {
                    var date = new Date(data.month + "-01");
                    
                    if (firstData) {
                        minDate = date;
                        firstData = false;
                    }
                    maxDate = date;
                    
                    balanceSeries.append(date.getTime(), data.balance);
                    minValue = Math.min(minValue, data.balance);
                    maxValue = Math.max(maxValue, data.balance);
                });
            }
            
            if (!firstData) { // Si des données ont été ajoutées
                // Configurer les axes
                dateAxis.min = minDate;
                dateAxis.max = maxDate;
                
                // Ajouter une marge de 10% aux valeurs min/max
                var margin = Math.max((maxValue - minValue) * 0.1, 100);
                valueAxis.min = minValue - margin;
                valueAxis.max = maxValue + margin;
            }
        }
    }

    // Connexion aux changements de données
    Connections {
        target: chartData
        enabled: chartData !== null

        function onMonthlyDataChanged() {
            chartView.updateData()
        }

        function onDailyDataChanged() {
            chartView.updateData()
        }
    }

    Component.onCompleted: {
        chartView.updateData()
    }
} 