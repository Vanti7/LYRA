import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts

Item {
    id: root
    width: parent.width
    height: parent.height

    required property var chartData

    // Fonction utilitaire pour créer une date QML valide
    function createDate(year, month, day) {
        return new Date(Date.UTC(year, month, day))
    }

    ColumnLayout {
        anchors.fill: parent
        spacing: 16

        Label {
            text: qsTr("Analyse du budget")
            font.pixelSize: 20
            font.bold: true
            Layout.alignment: Qt.AlignHCenter
        }

        Item {
            id: chartsContainer
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.minimumHeight: 800

            Item {
                id: topChartsContainer
                anchors {
                    left: parent.left
                    right: parent.right
                    top: parent.top
                }
                height: parent.height * 0.6

                // Camembert des dépenses
                ChartView {
                    id: pieChart
                    anchors {
                        left: parent.left
                        top: parent.top
                        bottom: parent.bottom
                    }
                    width: (parent.width - 16) / 2
                    antialiasing: true
                    theme: ChartView.ChartThemeDark
                    title: qsTr("Répartition des dépenses")
                    legend.visible: true
                    legend.alignment: Qt.AlignRight
                    animationOptions: ChartView.SeriesAnimations

                    PieSeries {
                        id: expensePieSeries
                        onSliceAdded: function(slice) {
                            slice.labelVisible = true
                            slice.labelPosition = PieSlice.LabelOutside
                            slice.labelColor = "#FFFFFF"
                        }
                    }
                }

                // Histogramme revenus/dépenses
                ChartView {
                    id: barChart
                    anchors {
                        right: parent.right
                        top: parent.top
                        bottom: parent.bottom
                    }
                    width: (parent.width - 16) / 2
                    antialiasing: true
                    theme: ChartView.ChartThemeDark
                    title: qsTr("Évolution mensuelle")
                    legend.visible: true
                    legend.alignment: Qt.AlignBottom
                    animationOptions: ChartView.SeriesAnimations

                    BarCategoryAxis {
                        id: axisX
                        titleText: qsTr("Mois")
                        titleVisible: true
                        labelsColor: "#FFFFFF"
                    }

                    ValueAxis {
                        id: axisY
                        titleText: qsTr("Montant (€)")
                        titleVisible: true
                        labelsColor: "#FFFFFF"
                        min: 0
                    }

                    BarSeries {
                        id: barSeries
                        axisX: axisX
                        axisY: axisY
                        
                        BarSet { 
                            id: incomeSet
                            label: qsTr("Revenus")
                            color: "#4CAF50"
                            borderColor: "#388E3C"
                        }
                        
                        BarSet { 
                            id: expenseSet
                            label: qsTr("Dépenses")
                            color: "#F44336"
                            borderColor: "#D32F2F"
                        }
                    }
                }
            }

            // Graphique en ligne du solde
            ChartView {
                id: balanceChart
                anchors {
                    left: parent.left
                    right: parent.right
                    top: topChartsContainer.bottom
                    bottom: parent.bottom
                    topMargin: 16
                }
                antialiasing: true
                theme: ChartView.ChartThemeDark
                title: qsTr("Évolution du solde")
                legend.visible: false
                animationOptions: ChartView.SeriesAnimations

                LineSeries {
                    id: balanceSeries
                    name: qsTr("Solde")
                    axisX: DateTimeAxis {
                        id: balanceAxisX
                        format: "MMM yyyy"
                        titleText: qsTr("Mois")
                        titleVisible: true
                        labelsColor: "#FFFFFF"
                        min: root.createDate(2025, 0, 1) // Date par défaut
                        max: root.createDate(2025, 11, 31)
                    }
                    axisY: ValueAxis {
                        id: balanceAxisY
                        titleText: qsTr("Solde (€)")
                        titleVisible: true
                        labelsColor: "#FFFFFF"
                        min: 0
                        max: 1000
                    }
                    color: "#64B5F6"
                    width: 2
                }
            }
        }
    }

    function updatePieChart() {
        console.log("Updating pie chart with data:", JSON.stringify(root.chartData.expensesByCategory))
        expensePieSeries.clear()
        
        if (!root.chartData || !root.chartData.expensesByCategory) return
        
        var data = root.chartData.expensesByCategory
        var total = 0
        
        // Calculer le total pour les pourcentages
        for (var i = 0; i < data.length; i++) {
            total += data[i].amount
        }
        
        // Ajouter seulement les catégories non nulles
        for (var i = 0; i < data.length; i++) {
            if (data[i].amount > 0) {
                var percentage = (data[i].amount / total * 100).toFixed(1)
                var slice = expensePieSeries.append(
                    data[i].category + "\n" + data[i].amount.toFixed(2) + "€\n" + percentage + "%",
                    data[i].amount
                )
            }
        }
    }

    function updateBarChart() {
        console.log("Updating bar chart with data:", JSON.stringify(root.chartData.monthlyData))
        if (!root.chartData || !root.chartData.monthlyData) return
        
        var data = root.chartData.monthlyData
        var months = []
        var incomes = []
        var expenses = []
        var maxValue = 0
        
        for (var i = 0; i < data.length; i++) {
            months.push(data[i].month)
            incomes.push(data[i].income)
            expenses.push(data[i].expenses)
            maxValue = Math.max(maxValue, data[i].income, data[i].expenses)
        }
        
        axisX.categories = months
        axisY.max = maxValue * 1.2  // Ajouter 20% de marge
        
        incomeSet.values = incomes
        expenseSet.values = expenses
    }

    function updateBalanceChart() {
        console.log("Updating balance chart with data:", JSON.stringify(root.chartData.monthlyData))
        balanceSeries.clear()
        
        if (!root.chartData || !root.chartData.monthlyData || root.chartData.monthlyData.length === 0) {
            // Valeurs par défaut si pas de données
            balanceAxisX.min = root.createDate(2025, 0, 1)
            balanceAxisX.max = root.createDate(2025, 11, 31)
            balanceAxisY.min = 0
            balanceAxisY.max = 1000
            return
        }
        
        var data = root.chartData.monthlyData
        var minBalance = 0
        var maxBalance = 0
        var minDate = null
        var maxDate = null
        
        for (var i = 0; i < data.length; i++) {
            var balance = data[i].balance
            var parts = data[i].month.split('-')
            var date = root.createDate(parseInt(parts[0]), parseInt(parts[1]) - 1, 1)
            var timestamp = date.getTime()
            
            if (i === 0) {
                minDate = date
                maxDate = date
            } else {
                if (date < minDate) minDate = date
                if (date > maxDate) maxDate = date
            }
            
            balanceSeries.append(timestamp, balance)
            minBalance = Math.min(minBalance, balance)
            maxBalance = Math.max(maxBalance, balance)
        }
        
        // Ajout d'un mois au minDate et maxDate pour avoir une meilleure plage
        minDate.setMonth(minDate.getMonth() - 1)
        maxDate.setMonth(maxDate.getMonth() + 1)
        
        // Ajuster l'axe Y pour montrer les valeurs négatives si nécessaire
        balanceAxisY.min = minBalance < 0 ? minBalance * 1.2 : 0
        balanceAxisY.max = maxBalance * 1.2 || 1000 // Valeur par défaut si maxBalance est 0
        
        // Ajuster l'axe X pour les dates
        balanceAxisX.min = minDate
        balanceAxisX.max = maxDate
    }

    Connections {
        target: root.chartData
        function onDataChanged() {
            root.updatePieChart()
            root.updateBarChart()
            root.updateBalanceChart()
        }
    }

    Component.onCompleted: {
        if (root.chartData) {
            root.updatePieChart()
            root.updateBarChart()
            root.updateBalanceChart()
        }
    }
}
