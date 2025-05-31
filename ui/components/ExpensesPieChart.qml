import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts

ChartView {
    id: root
    title: qsTr("Répartition des dépenses par catégorie")
    antialiasing: true
    theme: ChartView.ChartThemeDark
    backgroundColor: "#2C2C2C"
    Layout.fillWidth: true
    Layout.fillHeight: true
    Layout.minimumHeight: 200
    Layout.minimumWidth: 250
    margins.top: 0
    margins.bottom: 0
    margins.left: 0
    margins.right: 0
    legend.visible: true
    legend.alignment: Qt.AlignRight
    legend.color: "#FFFFFF"
    legend.labelColor: "#FFFFFF"

    required property var chartData

    // Série pour les dépenses
    PieSeries {
        id: pieSeries
        size: 0.9
        holeSize: 0.0

        // Couleurs pour les catégories
        readonly property var colors: [
            "#4CAF50", "#8BC34A", "#CDDC39", "#FFEB3B", "#FFC107",
            "#FF9800", "#FF5722", "#F44336", "#E91E63", "#9C27B0"
        ]
    }

    // Mise à jour des données
    function update() {
        if (!chartData || !chartData.expensesByCategory) return;
        
        // Vider la série
        pieSeries.clear();
        
        // Calculer le total des dépenses
        var total = 0;
        chartData.expensesByCategory.forEach(function(data) {
            total += data.amount;
        });
        
        // Ajouter les segments
        if (total > 0) {
            chartData.expensesByCategory.forEach(function(data, index) {
                if (data.amount > 0) {
                    var percentage = (data.amount / total * 100).toFixed(1);
                    var slice = pieSeries.append(
                        data.category + "\n" + data.amount.toFixed(2) + "€\n" + percentage + "%",
                        data.amount
                    );
                    slice.color = pieSeries.colors[index % pieSeries.colors.length];
                    slice.borderColor = slice.color;
                    slice.borderWidth = 2;
                    slice.labelVisible = true;
                    slice.labelPosition = PieSlice.LabelOutside;
                    slice.labelColor = "#FFFFFF";
                }
            });
        } else {
            var slice = pieSeries.append(qsTr("Aucune dépense"), 1);
            slice.color = "#666666";
            slice.borderColor = "#666666";
            slice.labelVisible = true;
            slice.labelPosition = PieSlice.LabelOutside;
            slice.labelColor = "#AAAAAA";
        }
    }

    // Connexion aux changements de données
    Connections {
        target: chartData
        enabled: chartData !== null

        function onExpensesByCategoryChanged() {
            update()
        }
    }

    Component.onCompleted: {
        update()
    }
} 